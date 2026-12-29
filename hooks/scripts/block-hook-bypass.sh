#!/bin/sh
# PreToolUse hook for Bash: refuse a Git command that skips the git hooks.
# The rule is R-127 of rbe/ralfskills.
#
# The pre-push hook refuses a push of content that make gates did not
# check. `git push --no-verify`, `git commit --no-verify`, and a changed
# core.hooksPath skip it. The owner may still use them in an own terminal.
# An agent runs make gates instead.
#
# The awk program reads the command as a shell does: quotes, comments,
# command substitutions, here-documents, and the text of `sh -c` and `eval`.
# So a commit message that names the option passes. It runs nothing, so it
# does not see a bypass that a variable, an alias, or a script file holds.

. "$(dirname "$0")/hook-command.sh"

command=$(read_hook_command) || exit 2

# Prints "bypass" when the command on stdin skips the git hooks.
find_bypass() {
  awk '
    { source = source $0 "\n" }
    END {
      read_text(source)
      if (bypass) print "bypass"
    }

    # Reads one text as shell code. The text, the position, and the length
    # are global, so a nested text saves and restores them.
    function read_text(code,    old_text, old_at, old_size) {
      old_text = text; old_at = at; old_size = size
      text = code; at = 1; size = length(code)
      read_commands("")
      text = old_text; at = old_at; size = old_size
    }

    # Reads commands up to the character "closer", or to the end of the
    # text. "words" holds the words of one command, each after a \002.
    function read_commands(closer,    c, next_c, words, word, open, heredocs, end) {
      while (at <= size && !bypass) {
        c = substr(text, at, 1)
        next_c = substr(text, at + 1, 1)
        if (c == "\\") {
          if (next_c != "\n") { word = word next_c; open = 1 }
          at += 2
        } else if (c == "\047") {
          end = index(substr(text, at + 1), "\047")
          if (!end) end = size
          word = word substr(text, at + 1, end - 1); open = 1
          at += end + 1
        } else if (c == "\"") {
          at++
          word = word read_double_quotes(); open = 1
        } else if (c == "$" && next_c == "(") {
          read_substitution()
          word = word "\003"; open = 1
        } else if (c == "`" && closer != "`") {
          at++
          read_commands("`")
          word = word "\003"; open = 1
        } else if (c == "#" && !open) {
          while (at <= size && substr(text, at, 1) != "\n") at++
        } else if (c == "<" && next_c == "<" && substr(text, at + 2, 1) != "<") {
          if (open) words = words "\002" word
          word = ""; open = 0
          at += 2
          heredocs = heredocs "\002" (is_shell_command(words) ? "run" : "skip") read_delimiter()
        } else if (c == "&" && (next_c == ">" || (at > 1 && substr(text, at - 1, 1) ~ /[<>]/))) {
          word = word c; open = 1
          at++
        } else if (c ~ /[ \t\n;&|()`]/) {
          if (open) words = words "\002" word
          word = ""; open = 0
          at++
          if (c == " " || c == "\t") continue
          check_command(words)
          words = ""
          if (c == "\n" && heredocs != "") { read_heredocs(heredocs); heredocs = "" }
          if (c == closer) return
          if (c == "(") read_commands(")")
        } else {
          word = word c; open = 1
          at++
        }
      }
      if (open) words = words "\002" word
      check_command(words)
    }

    # Reads $(commands). $((1 << 2)) holds no command and no here-document.
    function read_substitution(    end) {
      if (substr(text, at, 3) == "$((" && (end = index(substr(text, at), "))"))) {
        at += end + 1
      } else {
        at += 2
        read_commands(")")
      }
    }

    # Returns the text up to the closing double quote and reads each command
    # substitution in it.
    function read_double_quotes(    c, value) {
      while (at <= size) {
        c = substr(text, at, 1)
        if (c == "\"") { at++; return value }
        if (c == "\\") {
          c = substr(text, at + 1, 1)
          if (c != "\n") value = value (c ~ /[$`"\\]/ ? "" : "\\") c
          at += 2
        } else if (c == "$" && substr(text, at + 1, 1) == "(") {
          read_substitution()
          value = value "\003"
        } else if (c == "`") {
          at++
          read_commands("`")
          value = value "\003"
        } else {
          value = value c
          at++
        }
      }
      return value
    }

    # Returns the delimiter of a here-document, with "-" before it for <<-.
    function read_delimiter(    dash, delimiter) {
      if (substr(text, at, 1) == "-") { dash = "-"; at++ }
      while (substr(text, at, 1) ~ /[ \t]/) at++
      while (at <= size && substr(text, at, 1) !~ /[ \t\n;&|()<>]/) {
        delimiter = delimiter substr(text, at, 1)
        at++
      }
      gsub(/["\047\\]/, "", delimiter)
      return (dash == "" ? "=" : dash) delimiter
    }

    # Skips the text of each here-document. A shell runs the text it gets.
    function read_heredocs(heredocs,    list, count, i, run, dash, delimiter, line, end, body) {
      count = split(substr(heredocs, 2), list, "\002")
      for (i = 1; i <= count; i++) {
        run = sub(/^run/, "", list[i])
        if (!run) sub(/^skip/, "", list[i])
        dash = substr(list[i], 1, 1)
        delimiter = substr(list[i], 2)
        body = ""
        while (at <= size) {
          end = index(substr(text, at), "\n")
          if (!end) end = size - at + 2
          line = substr(text, at, end - 1)
          at += end
          if (dash == "-") sub(/^\t+/, "", line)
          if (line == delimiter) break
          body = body line "\n"
        }
        if (run) read_text(body)
      }
    }

    function base_name(word) {
      sub(/^.*\//, "", word)
      return word
    }

    function is_shell(word) {
      return base_name(word) ~ /^(ba|da|z|k)?sh$/
    }

    function is_shell_command(words,    list, count, i) {
      count = split(substr(words, 2), list, "\002")
      i = command_at(list, count)
      return i && is_shell(list[i])
    }

    # Returns the place of git, a shell, eval, or export in a command, after
    # assignments, shell keywords, and commands that start another one. Returns
    # 0 for any other command.
    function command_at(list, count,    i, started) {
      for (i = 1; i <= count; i++) {
        if (base_name(list[i]) == "git" || is_shell(list[i]) || list[i] ~ /^(eval|export)$/) return i
        if (base_name(list[i]) ~ /^(sudo|doas|env|command|exec|builtin|nohup|time|nice|timeout|xargs)$/) started = 1
        else if (list[i] !~ /^([A-Za-z_][A-Za-z0-9_]*=.*|if|then|elif|else|do|while|until|!|[{])$/ && !started) return 0
      }
      return 0
    }

    function names_hooks_path(word) {
      return tolower(word) ~ /(^|[=\047])core\.hookspath([=\047]|$)/
    }

    function check_command(words,    list, count, i, place, code) {
      if (words == "") return
      count = split(substr(words, 2), list, "\002")
      place = command_at(list, count)
      for (i = 1; i <= count && (i < place || !place); i++) {
        if (list[i] ~ /^GIT_CONFIG_/ && names_hooks_path(list[i])) bypass = 1
      }
      if (!place) return
      if (list[place] == "export") {
        for (i = place + 1; i <= count; i++) if (list[i] ~ /^GIT_CONFIG_/ && names_hooks_path(list[i])) bypass = 1
      } else if (list[place] == "eval") {
        for (i = place + 1; i <= count; i++) code = code " " list[i]
        read_text(code "\n")
      } else if (is_shell(list[place])) {
        for (i = place + 1; i < count; i++) {
          if (list[i] ~ /^-[A-Za-z]*c[A-Za-z]*$/) { read_text(list[i + 1] "\n"); return }
        }
      } else {
        check_git(list, count, place + 1)
      }
    }

    function check_git(list, count, i,    name) {
      for (; i <= count && list[i] ~ /^-/; i++) {
        if (list[i] ~ /^(-c|--config-env)$/) {
          i++
          if (names_hooks_path(list[i])) bypass = 1
        } else if (list[i] ~ /^--config-env=/) {
          if (names_hooks_path(list[i])) bypass = 1
        } else if (list[i] ~ /^(-C|--git-dir|--work-tree|--namespace)$/) i++
      }
      name = list[i]
      if (name == "config") check_git_config(list, count, i + 1)
      if (name == "push" || name == "commit") check_git_options(list, count, i + 1, name)
    }

    # Reading or removing the setting restores the hooks, so both pass.
    function check_git_config(list, count, i,    key) {
      for (; i <= count; i++) {
        if (list[i] ~ /^(get|unset|--get|--get-all|--unset|--unset-all)$/) return
        if (key && list[i] !~ /^[0-9]*[<>]/) bypass = 1
        if (tolower(list[i]) == "core.hookspath") key = 1
      }
    }

    # The value of an option, such as a commit message, is no option. Git
    # takes a short form of --no-verify. -n skips the hooks of a commit only.
    function check_git_options(list, count, i, name) {
      for (; i <= count && list[i] != "--"; i++) {
        if (length(list[i]) > 5 && index("--no-verify", list[i]) == 1) bypass = 1
        if (name == "commit") {
          if (list[i] ~ /^-[aeopqsvz]*n/) bypass = 1
          if (list[i] ~ /^(-[aeopqsvz]*[mFCct]|--(message|file|author|date|template|trailer|fixup|squash|cleanup|reuse-message|reedit-message|pathspec-from-file))$/) i++
        } else if (list[i] ~ /^(-o|--push-option|--repo|--receive-pack|--exec)$/) i++
      }
    }
  '
}

found=$(printf '%s\n' "$command" | find_bypass) || {
  echo "Guard hook $0: awk cannot read the command. The hook blocks the command." >&2
  exit 2
}
if [ -n "$found" ]; then
  deny 'This command skips the git hooks. The pre-push hook refuses a push of content that make gates did not check. Run make gates, then commit exactly the checked content and push. Rule R-127 of rbe/ralfskills.'
fi
exit 0
