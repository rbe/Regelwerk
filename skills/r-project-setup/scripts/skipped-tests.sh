#!/bin/sh
# Prints how many tests a test run skipped, or "unknown".
#
#   skipped-tests.sh LOG START
#
# LOG is the output of the run. START is a file that was written when the run
# began. The script counts the skipped tests that a runner names in LOG:
# unittest, pytest, node --test, Vitest, Jest, bats, and go test -v. Gradle
# prints no count, so the script also reads each TEST-*.xml under a
# test-results folder that is newer than START. "unknown" says that no runner
# named a result: go test without -v, a Gradle task that was up to date, or a
# command that runs no test.
set -eu
log=$1
start=$2

# Prints the <testsuite> tag of each new JUnit file of Gradle.
new_suites() {
  find . '(' -name .git -o -name .claude -o -name node_modules -o -name apm_modules ')' -prune \
    -o -path '*/test-results/*' -name 'TEST-*.xml' -newer "$start" -exec grep -h '<testsuite ' '{}' ';'
}

suites=$(new_suites)
{
  cat "$log"
  printf '\n%s\n' "$suites"
} | awk '
  # The number before a word, as in "2 skipped".
  function before(word,  text) {
    if (!match($0, "[0-9]+ " word)) return 0
    text = substr($0, RSTART, RLENGTH)
    return text + 0
  }
  function found(count) { seen = 1; skipped += count }
  BEGIN { colour = sprintf("%c", 27) "[[][0-9;]*m" }
  { gsub(colour, ""); sub(/\r$/, "") }
  # unittest: "OK (skipped=2)"
  /^(OK|FAILED)( \(.*\))?$/ {
    count = 0
    if (match($0, /skipped=[0-9]+/)) count = substr($0, RSTART + 8, RLENGTH - 8)
    found(count + 0); next
  }
  # pytest: "3 passed, 2 skipped in 0.10s"
  /^=* ?[0-9]+ (passed|failed|skipped|deselected|xfailed|xpassed|warning|error).* in [0-9.:]+ ?s/ { found(before("skipped")); next }
  # node --test: "# skipped 2". It also writes TAP lines, and this sum replaces them.
  /^[^ ]+ skipped [0-9]+$/ { found($3 + 0); node = 1; next }
  # Vitest: "Tests  3 passed | 2 skipped (5)". Jest: "Tests: 2 skipped, 5 total"
  /^ *Tests:? +[0-9]+ / { found(before("skipped")); next }
  # bats on a terminal: "5 tests, 0 failures, 2 skipped"
  /^[0-9]+ tests?, [0-9]+ failures?/ { found(before("skipped")); next }
  # bats in a log, and any other TAP: "ok 2 name # skip reason"
  /^(not )?ok [0-9]+/ { seen = 1; tap += tolower($0) ~ /# skip/; next }
  # go test -v
  /^ *--- (PASS|SKIP|FAIL): / { found($2 == "SKIP:"); next }
  /^ *<testsuite / {
    count = 0
    if (match($0, / skipped="[0-9]+"/)) count = substr($0, RSTART + 10, RLENGTH - 11)
    found(count + 0)
  }
  END { print seen ? skipped + (node ? 0 : tap) : "unknown" }'
