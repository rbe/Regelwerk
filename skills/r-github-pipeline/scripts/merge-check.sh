#!/bin/sh
# Decides whether an agent may merge the branch without the owner.
# make merge-check runs it. It prints one line for each reason to wait and
# exits 1, or prints that nothing waits and exits 0. It reads Git and the
# files that make gates wrote. It changes nothing.
#
#   merge-check.sh BASE
#
# BASE is the commit that the branch starts from. The environment holds
# MERGE_HOLD_FILES (Git pathspecs separated by spaces), MERGE_COVERAGE_MIN
# (a percentage of the changed lines), and PRE_PUSH (the path of
# pre-push.sh, which compares a commit with build/gates.ok).
set -euf
base=$1
diff_report=build/coverage/diff.md
test_path='(^|/)(tests?|__tests__)/|(^|/)test_[^/]*\.py$|_test\.(go|py)$|\.(test|spec)\.[cm]?[jt]sx?$|\.bats$|(Tests?|Spec)\.(java|groovy)$'
test_start='^[[:space:]]*((async )?def test|func Test|@Test([^A-Za-z]|$)|@ParameterizedTest|(it|test)(\.each.*)?\(|@test |def ")'
test_skip='@(unittest\.)?skip|skipTest\(|mark\.(skip|xfail)|@(Disabled|Ignore)([^A-Za-z]|$)|(^|[^A-Za-z])t\.Skip|(it|test|describe)\.(skip|todo|only)|(^|[^A-Za-z])x(it|describe)\(|^[[:space:]]*skip([[:space:]]|$)'
waits=0

wait_for_owner() {
  printf 'merge-check: waits for the owner: %s\n' "$1"
  waits=1
}

# Prints the lines of stdin as one line.
one_line() {
  paste -sd ' ' -
}

# Keeps the paths of test files.
only_tests() {
  grep -E "$test_path" || true
}

check_gates() {
  head=$(git rev-parse HEAD)
  if ! message=$(printf 'HEAD %s refs/heads/branch 0\n' "$head" | sh "$PRE_PUSH" 2>&1); then
    message=$(printf '%s\n' "$message" | one_line)
    wait_for_owner "make gates did not pass for this commit. $message"
  fi
  if [ -n "$(git status --porcelain)" ]; then
    wait_for_owner "the working tree has changes that are not committed."
  fi
}

check_files() {
  # shellcheck disable=SC2086
  held=$(git diff --no-renames --name-only "$base" HEAD -- $MERGE_HOLD_FILES | one_line)
  if [ -n "$held" ]; then
    wait_for_owner "the change touches files of MERGE_HOLD_FILES: $held"
  fi
  settings=$(git diff --name-only -G'^MERGE_(HOLD_FILES|COVERAGE_MIN|WITHOUT_CI)[[:space:]]*[:?+]?=' "$base" HEAD -- Makefile '*.mk' | one_line)
  if [ -n "$settings" ]; then
    wait_for_owner "the change alters a setting of merge-check in: $settings"
  fi
}

# diff-cover writes "- **Total**: 12 lines" and "- **Missing**: 3 lines"
# for each report, and no such line when no changed line can be covered.
check_coverage() {
  if [ ! -f "$diff_report" ]; then
    wait_for_owner "$diff_report is missing. Run make gates."
    return 0
  fi
  total=$(awk '/\*\*Total\*\*:/ { n += $3 } END { print n + 0 }' "$diff_report")
  missing=$(awk '/\*\*Missing\*\*:/ { n += $3 } END { print n + 0 }' "$diff_report")
  covered=$((total - missing))
  if [ "$((covered * 100))" -lt "$((total * MERGE_COVERAGE_MIN))" ]; then
    wait_for_owner "tests run $covered of $total changed lines, less than $MERGE_COVERAGE_MIN percent."
  fi
}

# Prints the lines of the test files that the branch adds.
added_lines() {
  git diff --no-renames --name-only "$base" HEAD | only_tests | while IFS= read -r file; do
    git diff --no-renames --unified=0 "$base" HEAD -- ":(literal)$file" | sed -n '/^+++ /d; s/^+//p'
  done
}

# Prints the lines of the test files that the branch removes.
removed_lines() {
  git diff --no-renames --name-only "$base" HEAD | only_tests | while IFS= read -r file; do
    git diff --no-renames --unified=0 "$base" HEAD -- ":(literal)$file" | sed -n '/^--- /d; s/^-//p'
  done
}

check_tests() {
  deleted=$(git diff -M --diff-filter=D --name-only "$base" HEAD | only_tests | one_line)
  if [ -n "$deleted" ]; then
    wait_for_owner "the change deletes test files: $deleted"
  fi
  added=$(added_lines | grep -cE "$test_start" || true)
  removed=$(removed_lines | grep -cE "$test_start" || true)
  if [ "$removed" -gt "$added" ]; then
    wait_for_owner "the change removes $removed tests and adds $added."
  fi
  skipped=$(added_lines | grep -cE "$test_skip" || true)
  if [ "$skipped" -gt 0 ]; then
    wait_for_owner "new lines of the test files that skip a test or run only one: $skipped"
  fi
}

# The history file is deleted when the task closes, so the check reads its
# text from the commits of the branch.
check_review() {
  if ! git log -p --no-renames --format= "$base..HEAD" -- docs/history/ | grep -E '^\+regression: .' >/dev/null; then
    wait_for_owner "the Review section has no line 'regression:'."
  fi
  for file in $(git diff --diff-filter=A --name-only "$base" HEAD -- docs/roadmap/); do
    if git show "HEAD:$file" | grep -E '^kind: *defect' >/dev/null; then
      wait_for_owner "a finding is open: $file"
    fi
  done
}

check_gates
check_files
check_coverage
check_tests
check_review
if [ "$waits" -eq 0 ]; then
  printf '%s\n' "merge-check: nothing waits for the owner."
fi
exit "$waits"
