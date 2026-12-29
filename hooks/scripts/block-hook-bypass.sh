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
# does not see a bypass that a variable, an alias, or a script file holds, or
# that another program than echo or printf writes into a shell.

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

    # Reads one text as shell code. char holds the characters of the text and,
    # after them, those of a nested text, so at and size are places in char.
    function read_text(code,    old_at, old_size, part, count, i) {
      old_at = at; old_size = size
      count = split(code, part, "")
      for (i = 1; i <= count; i++) char[stored + i] = part[i]
      at = stored + 1; stored += count; size = stored
      read_commands("")
      stored -= count
      at = old_at; size = old_size
    }

    function at_char(place) {
      return place <= size ? char[place] : ""
    }

    # Adds a word to the words of a command. Each stands after a \002. The awk
    # of macOS also splits at a line break, so a \004 replaces it.
    function add_word(words, word) {
      gsub(/\n/, "\004", word)
      return words "\002" word
    }

    # Reads commands up to the character "closer", or to the end of the text.
    function read_commands(closer,    c, next_c, words, word, open, heredocs, piped, output) {
      while (at <= size && !bypass) {
        c = char[at]
        next_c = at_char(at + 1)
        if (c == "\\") {
          if (next_c != "\n") { word = word next_c; open = 1 }
          at += 2
        } else if (c == "\047") {
          at++
          word = word read_single_quotes(0); open = 1
        } else if (c == "$" && next_c == "\047") {
          at += 2
          word = word read_single_quotes(1); open = 1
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
          while (at <= size && char[at] != "\n") at++
        } else if (c == "<" && next_c == "<") {
          if (open) words = add_word(words, word)
          word = ""; open = 0
          at += 2
          if (at_char(at) == "<") { at++; words = add_word(words, "<<<") }
          else heredocs = heredocs "\002" (is_shell_command(words) ? "run" : "skip") read_delimiter()
        } else if (c == "&" && (next_c == ">" || (at > 1 && char[at - 1] ~ /[<>]/))) {
          word = word c; open = 1
          at++
        } else if (c == "(" && next_c == "(" && words == "" && !open && skip_arithmetic(at + 2)) {
          continue
        } else if (c ~ /[ \t\n;&|()`]/) {
          if (open) words = add_word(words, word)
          word = ""; open = 0
          at++
          if (c == " " || c == "\t") continue
          # A shell after a pipe runs the text of echo or of a here-document.
          if (piped && is_shell_command(words)) {
            gsub(/\002skip/, "\002run", heredocs)
            read_text(output "\n")
          }
          check_command(words)
          if (words != "") { piped = (c == "|"); output = printed_text(words) }
          words = ""
          if (c == "\n" && heredocs != "") { read_heredocs(heredocs); heredocs = "" }
          if (c == closer) return
          if (c == "(") read_commands(")")
        } else {
          word = word c; open = 1
          at++
        }
      }
      if (open) words = add_word(words, word)
      check_command(words)
    }

    # Moves behind the "))" that ends an arithmetic text, if there is one.
    function skip_arithmetic(place) {
      for (; place < size; place++) {
        if (char[place] == ")" && char[place + 1] == ")") { at = place + 2; return 1 }
      }
      return 0
    }

    # Reads $(commands). $((1 << 2)) holds no command and no here-document.
    function read_substitution() {
      if (at_char(at + 2) == "(" && skip_arithmetic(at + 3)) return
      at += 2
      read_commands(")")
    }

    # Returns the text up to the closing single quote. In $\047...\047, a
    # backslash escapes a character.
    function read_single_quotes(escapes,    c, piece, value) {
      for (; at <= size && char[at] != "\047"; at++) {
        c = char[at]
        if (escapes && c == "\\") {
          at++
          c = at_char(at)
          if (c == "n") c = "\n"
          if (c == "t") c = "\t"
        }
        piece = piece c
        if (length(piece) > 200) { value = value piece; piece = "" }
      }
      at++
      return value piece
    }

    # Returns the text up to the closing double quote and reads each command
    # substitution in it.
    function read_double_quotes(    c, piece, value) {
      while (at <= size && char[at] != "\"") {
        c = char[at]
        if (c == "\\") {
          c = at_char(at + 1)
          if (c != "\n") piece = piece (c ~ /[$`"\\]/ ? "" : "\\") c
          at += 2
        } else if (c == "$" && at_char(at + 1) == "(") {
          read_substitution()
          piece = piece "\003"
        } else if (c == "`") {
          at++
          read_commands("`")
          piece = piece "\003"
        } else {
          piece = piece c
          at++
        }
        if (length(piece) > 200) { value = value piece; piece = "" }
      }
      at++
      return value piece
    }

    # Returns the delimiter of a here-document, with "-" before it for <<-,
    # else "=".
    function read_delimiter(    dash, delimiter) {
      dash = "="
      if (at_char(at) == "-") { dash = "-"; at++ }
      while (at_char(at) ~ /^[ \t]$/) at++
      while (at <= size && char[at] !~ /[ \t\n;&|()<>]/) {
        delimiter = delimiter char[at]
        at++
      }
      gsub(/["\047\\]/, "", delimiter)
      return dash delimiter
    }

    # Skips the text of each here-document. A shell runs the text it gets.
    function read_heredocs(heredocs,    list, count, i, run, dash, delimiter, line, body) {
      count = split(substr(heredocs, 2), list, "\002")
      for (i = 1; i <= count; i++) {
        run = sub(/^run/, "", list[i])
        if (!run) sub(/^skip/, "", list[i])
        dash = substr(list[i], 1, 1)
        delimiter = substr(list[i], 2)
        body = ""
        while (at <= size) {
          line = ""
          for (; at <= size && char[at] != "\n"; at++) line = line char[at]
          at++
          if (dash == "-") sub(/^\t+/, "", line)
          if (line == delimiter) break
          if (run) body = body line "\n"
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

    # Returns the text that echo or printf prints, near enough to find a
    # command in it.
    function printed_text(words,    list, count, i, value) {
      count = split(substr(words, 2), list, "\002")
      if (list[1] !~ /^(echo|printf)$/) return ""
      for (i = 2; i <= count; i++) if (list[i] !~ /^-[neE]+$/) value = value list[i] " "
      gsub(/\004|\\n/, "\n", value)
      return value
    }

    function is_assignment(word) {
      return word ~ /^[A-Za-z_][A-Za-z0-9_]*=/
    }

    # Returns the place of the last word of a redirection that starts at i, or
    # 0 when no redirection starts there.
    function redirection_end(list, i) {
      if (list[i] !~ /^(&|[0-9]*)[<>]/) return 0
      return list[i] ~ /[<>&|]$/ ? i + 1 : i
    }

    # Returns the place of git, a shell, eval, or export in a command, after
    # assignments, redirections, shell keywords, and commands that start
    # another one. Returns 0 for any other command.
    function command_at(list, count,    i, started) {
      for (i = 1; i <= count; i++) {
        if (redirection_end(list, i)) { i = redirection_end(list, i); continue }
        if (base_name(list[i]) == "git" || is_shell(list[i]) || list[i] ~ /^(eval|export)$/) return i
        if (base_name(list[i]) ~ /^(sudo|doas|env|command|exec|builtin|nohup|setsid|time|nice|timeout|xargs|find)$/) started = 1
        else if (!is_assignment(list[i]) && list[i] !~ /^(if|then|elif|else|do|while|until|!|[{])$/ && !started) return 0
      }
      return 0
    }

    function names_hooks_path(word) {
      return tolower(word) ~ /(^|[=\047])core\.hookspath([=\047]|$)/
    }

    function sets_hooks_path(word) {
      return word ~ /^GIT_CONFIG_/ && names_hooks_path(word)
    }

    function read_code(code) {
      gsub(/\004/, "\n", code)
      read_text(code "\n")
    }

    function check_command(words,    list, count, i, place, code) {
      if (words == "") return
      count = split(substr(words, 2), list, "\002")
      place = command_at(list, count)
      for (i = 1; i <= count && (place ? i < place : is_assignment(list[i])); i++) {
        if (sets_hooks_path(list[i])) bypass = 1
      }
      if (!place) return
      if (list[place] == "export") {
        for (i = place + 1; i <= count; i++) if (sets_hooks_path(list[i])) bypass = 1
      } else if (list[place] == "eval") {
        for (i = place + 1; i <= count; i++) code = code " " list[i]
        read_code(code)
      } else if (is_shell(list[place])) {
        for (i = place + 1; i < count; i++) {
          if (list[i] ~ /^(-[A-Za-z]*c[A-Za-z]*|<<<)$/) { read_code(list[i + 1]); return }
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
        if (redirection_end(list, i)) { i = redirection_end(list, i); continue }
        if (key) bypass = 1
        if (tolower(list[i]) == "core.hookspath") key = 1
      }
    }

    # The value of an option, such as a commit message, is no option. Git
    # takes a short form of --no-verify. -n skips the hooks of a commit only.
    function check_git_options(list, count, i, name) {
      for (; i <= count && list[i] != "--"; i++) {
        if (length(list[i]) > 5 && index("--no-verify", list[i]) == 1) bypass = 1
        if (name == "commit") {
          if (list[i] ~ /^-[aeiopqsvz]*n/) bypass = 1
          if (list[i] ~ /^(-[aeiopqsvz]*[mFCct]|--(message|file|author|date|template|trailer|fixup|squash|cleanup|reuse-message|reedit-message|pathspec-from-file))$/) i++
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
