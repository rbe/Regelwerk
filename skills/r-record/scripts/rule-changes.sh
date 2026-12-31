#!/bin/sh
# Compares the ADRs and the requirement rows of the branch with those of its
# base, by their ids. make rule-changes, make pull-request, and
# make merge-check run it. It reads Git and changes nothing.
#
#   rule-changes.sh BASE list [LIMIT]
#   rule-changes.sh BASE held
#   rule-changes.sh BASE body FILE
#
# list prints each added, changed, or removed rule as Markdown, with the old
# and the new sentences. After LIMIT bytes of these texts it prints only the
# titles. held prints each rule in force that lost a sentence, its status, or
# its place: the reason (text or gone), the id, and the ids of the ADRs that
# supersede it. body prints the description FILE of a pull request with the
# current list in it.
#
# Links, emphasis, line breaks, numbers of list items, and the order of the
# sentences do not count. The sections Why and Context of an ADR are listed,
# and they do not hold.
set -euf
base=$1
# GitHub refuses a description of more than 65536 characters.
body_limit=60000
list_limit=30000

# Prints each line of the rule files of a commit as FILE, a tab, and LINE.
rule_lines() {
  status=0
  lines=$(git -c core.quotePath=false grep --text --no-color --no-line-number --no-column -e '' "$1" -- 'docs/adr/*.md' 'docs/requirements/*.md') || status=$?
  if [ "$status" -gt 1 ]; then return "$status"; fi
  printf '%s\n' "$lines" | REVISION="$1:" awk '
    index($0, ENVIRON["REVISION"]) == 1 {
      line = substr($0, length(ENVIRON["REVISION"]) + 1)
      end = index(line, ".md:") + 3
      printf "%s\t%s\n", substr(line, 1, end - 1), substr(line, end + 1)
    }'
}

# Reads the output of rule_lines and prints tab-separated records:
#   SIDE H ID STATUS TITLE FILE SUPERSEDED-IDS
#   SIDE S ID PART SENTENCE   (PART is rule or reason)
rule_records() {
  awk -F '\t' -v side="$1" '
    function trim(text) { gsub(/[ \t\r]+/, " ", text); sub(/^ /, "", text); sub(/ $/, "", text); return text }
    function unquote(text) { text = trim(text); if (text ~ /^".*"$/ || text ~ /^\047.*\047$/) text = substr(text, 2, length(text) - 2); return text }
    function without_links(text,   link, label) {
      gsub(/<a id="[^"]*"><\/a>/, "", text)
      while (match(text, /\[[^][]*\]\([^()]*\)/)) {
        link = substr(text, RSTART, RLENGTH)
        label = substr(link, 2, index(link, "](") - 2)
        text = substr(text, 1, RSTART - 1) label substr(text, RSTART + RLENGTH)
      }
      return trim(text)
    }
    function head() {
      print side, "H", id, status, title, file, superseded
    }
    function sentences(text,   parts, count, i) {
      text = without_links(text)
      gsub(/[.] /, ".\001", text)
      count = split(text, parts, "\001")
      for (i = 1; i <= count; i++) if (parts[i] != "") print side, "S", id, part, parts[i]
    }
    function finish() { if (paragraph != "") sentences(paragraph); paragraph = "" }
    function row(line,   cells, count, i, text) {
      gsub(/\\[|]/, "\002", line)
      sub(/^[ \t]*[|]/, "", line)
      sub(/[|][ \t\r]*$/, "", line)
      count = split(line, cells, "|")
      for (i = 1; i <= count; i++) { gsub(/\002/, "|", cells[i]); cells[i] = without_links(cells[i]) }
      if (cells[1] == "Id") {
        status_at = 0
        for (i = 2; i <= count; i++) if (tolower(cells[i]) == "status") status_at = i
        return
      }
      if (cells[1] !~ /^[A-Z]+-[0-9]/) return
      id = cells[1]; title = cells[2]; superseded = ""; part = "rule"
      status = status_at ? cells[status_at] : "in force"
      head()
      text = ""
      for (i = 3; i <= count; i++) if (i != status_at) text = text (text == "" ? "" : " | ") cells[i]
      sentences(text)
    }
    # Reads one line of the body of an ADR. The first heading repeats the title.
    function body_line(line) {
      if (line ~ /^[ \t]*(```|~~~)/) { finish(); fence = !fence; return }
      if (fence) { finish(); if (trim(line) != "") print side, "S", id, part, trim(line); return }
      if (line ~ /^# /) { finish(); return }
      if (line ~ /^##/) {
        finish()
        if (line ~ /^## /) part = (line ~ /^## (Why|Context)[ \t]*$/) ? "reason" : "rule"
        if (part == "rule") sentences(line)
        return
      }
      if (line ~ /^[ \t]*$/) { finish(); return }
      if (line ~ /^[ \t]*[|]/) { finish(); if (line !~ /^[-|: \t]+$/) sentences(line); return }
      if (line ~ /^[ \t]*([-*+]|[0-9]+[.)])[ \t]/) { finish(); sub(/^[ \t]*([-*+]|[0-9]+[.)])[ \t]+/, "", line) }
      paragraph = paragraph (paragraph == "" ? "" : " ") line
    }
    BEGIN { OFS = "\t" }
    { file = $1; line = substr($0, length(file) + 2); sub(/\r$/, "", line) }
    file != last {
      finish()
      last = file; number = 0; front = fence = status_at = 0
      id = status = title = superseded = ""; part = "rule"
    }
    { number++ }
    file ~ /(^|\/)template[.]md$/ { next }
    file ~ /^docs\/requirements\// { if (line ~ /^[ \t]*[|]/) row(line); next }
    number == 1 && line == "---" { front = 1; next }
    front && line == "---" { front = 0; if (id != "") head(); next }
    front {
      key = line; sub(/:.*/, "", key); value = line; sub(/^[^:]*:/, "", value)
      if (key == "id") id = unquote(value)
      if (key == "status") status = unquote(value)
      if (key == "title") title = unquote(value)
      if (key == "supersedes") { gsub(/[][,"\047]/, " ", value); superseded = trim(value) }
      next
    }
    id == "" { next }
    { body_line(line) }
    END { finish() }'
}

# Reads the records of both sides and prints the list or the held rules. $1
# is the mode, list or held, and $2 is the limit of the texts in bytes.
compare() {
  awk -F '\t' -v mode="$1" -v limit="$2" '
    function key(text) { gsub(/[*_`]/, "", text); sub(/[.,;:]+$/, "", text); return text }
    function html(text) { gsub(/&/, "\\&amp;", text); gsub(/</, "\\&lt;", text); gsub(/>/, "\\&gt;", text); return text }
    function in_force(side, id) { return status[side, id] == "Accepted" || status[side, id] == "in force" }
    # Keeps the sentences of one side that the other side does not have.
    function only_in(side, other, id, sign,   seen, left, i, name, text) {
      split("", left)
      for (i = 1; i <= count[other, id]; i++) left[part[other, id, i] key(sentence[other, id, i])]++
      text = ""; lost = 0
      for (i = 1; i <= count[side, id]; i++) {
        name = part[side, id, i] key(sentence[side, id, i])
        if (left[name] > 0) { left[name]--; continue }
        text = text sign " " sentence[side, id, i] "\n"
        if (part[side, id, i] == "rule") lost++
      }
      return text
    }
    function print_rule(word, id, side, texts,   place) {
      place = "<code>" html(file[side, id]) "</code>"
      print "<details><summary>" word ": <b>" html(id) "</b> " html(title[side, id]) " (" place ")</summary>"
      print ""
      if (length(texts) == 0) print "The text is the same."
      else if (used + length(texts) > limit) print "The text is too long for this list. The diff of the file shows it."
      else { used += length(texts); print "```diff"; printf "%s", texts; print "```" }
      print ""
      print "</details>"
    }
    function report(id,   old_text, new_text, dropped, changed) {
      if (!(("old", id) in status)) {
        if (mode == "list") print_rule("Added" (in_force("new", id) ? "" : ", " status["new", id]), id, "new", only_in("new", "old", id, "+"))
        return
      }
      old_text = only_in("old", "new", id, "-"); dropped = lost
      if (!(("new", id) in status)) {
        if (mode == "list") print_rule("Removed", id, "old", old_text)
        else if (in_force("old", id)) print "gone\t" id "\t" successors[id]
        return
      }
      new_text = only_in("new", "old", id, "+")
      if (mode == "held") {
        if (in_force("old", id) && !in_force("new", id)) print "gone\t" id "\t" successors[id]
        else if (in_force("old", id) && dropped) print "text\t" id "\t"
        return
      }
      if (title["old", id] != title["new", id]) {
        old_text = "- Title: " title["old", id] "\n" old_text
        new_text = "+ Title: " title["new", id] "\n" new_text
      }
      changed = "Changed"
      if (status["old", id] != status["new", id]) changed = "Changed from " status["old", id] " to " status["new", id]
      else if (old_text new_text == "") return
      print_rule(changed, id, "new", old_text new_text)
    }
    $2 == "H" {
      status[$1, $3] = $4; title[$1, $3] = $5; file[$1, $3] = $6
      if (!($3 in known)) { known[$3] = 1; order[++rules] = $3 }
      if ($1 == "new" && in_force("new", $3)) {
        total = split($7, ids, " ")
        for (i = 1; i <= total; i++) successors[ids[i]] = successors[ids[i]] $3 " "
      }
      next
    }
    $2 == "S" { n = ++count[$1, $3]; part[$1, $3, n] = $4; sentence[$1, $3, n] = $5 }
    END { for (r = 1; r <= rules; r++) report(order[r]) }'
}

# Compares the base with HEAD. $1 and $2 are the arguments of compare.
rule_changes() {
  old=$(rule_lines "$base")
  new=$(rule_lines HEAD)
  if [ "$old" = "$new" ]; then return 0; fi
  old=$(printf '%s\n' "$old" | rule_records old)
  new=$(printf '%s\n' "$new" | rule_records new)
  printf '%s\n%s\n' "$old" "$new" | compare "$1" "$2"
}

# Puts the list into the description, in place of an older list, or else
# before the first text of a history file.
body() {
  size=$(wc -c < "$1")
  limit=$((body_limit - size))
  if [ "$limit" -gt "$list_limit" ]; then limit=$list_limit; fi
  list=$(rule_changes list "$limit")
  LIST=$list awk '
    function put_list() {
      if (done) return
      done = 1
      if (ENVIRON["LIST"] == "") return
      print start; print "## Changed rules"; print ""; print ENVIRON["LIST"]; print end
      placed = 1
    }
    BEGIN { start = "<!-- rule-changes: start -->"; end = "<!-- rule-changes: end -->" }
    NR == FNR { line = $0; sub(/\r$/, "", line); if (line == start) old = 1; next }
    { line = $0; sub(/\r$/, "", line) }
    line == start { inside = 1; put_list(); next }
    inside { if (line == end) inside = 0; next }
    !old && !done && /^<!-- history: / { put_list(); if (placed) print "" }
    { print }
    END { if (!done) { if (ENVIRON["LIST"] != "") print ""; put_list() } }' "$1" "$1"
}

case "$2" in
  list) rule_changes list "${3:-$list_limit}" ;;
  held) rule_changes held 0 ;;
  body) body "$3" ;;
  *) printf '%s\n' "rule-changes: the mode is list, held, or body, and not '$2'." >&2; exit 2 ;;
esac
