---
id: H-2026-12-29-count-skipped-tests
title: Show the number of skipped tests in the result line
adrs: [R-2026-12-29-9d8, R-206]
skills: [r-develop, r-review, r-record, r-shell, r-python, r-go]
roadmap: []
proposals: []
---

# Show the number of skipped tests in the result line

## Plan

`r-plan` was not invoked, because the owner asked on 29 December 2026 to build idea 9 of a report. The scope: the one-line result of the test targets shows the number of skipped tests, and `r-review` treats a skipped test as not run. Out of scope: a skipped test does not fail a target, and `make merge-check` stays as it is.

## Develop

`contract.mk` calls the new script `skipped-tests.sh` after `test`, `integration`, and `pod-test`. The outputs in the test file come from real runs of unittest, pytest, `node --test`, Vitest, Jest, bats, and `go test -v`. The count was the same under mawk, gawk, original-awk, and BusyBox awk. A real Gradle run with one ignored JUnit test gave 1, and a second run, which was up to date, gave `at least 0`. The Go template now runs `go test -v`, because `go test` without `-v` hides a skipped test. A Go project that has its Makefile already sees `unknown` until it adds `-v`.

## Review

shell: `skipped-tests.sh` is POSIX sh. python and go: the test file and the Go template. security: the script reads the log and the JUnit files and runs no text from them. observability: the result line has one more sentence. performance: one `find` run for each test target. privacy, ux-ui-design, api-design: not applicable, because there is no personal data, no screen, and no route.

`r-reviewer` returned 6 findings, and all were fixed. A summary of `node --test` dropped the skips of bats in the same log. A folder that `find` cannot read ended the count. The line of a failed target had no number. A Gradle test task that was up to date hid its skipped tests, so the line now says `at least`. The Go template runs once more without `-v` after a failure, so the failed test stands at the end of the log. `r-review` now reads the number of `pod-test` too.

The second read found each finding removed and 3 small faults, which are fixed: a run that was all up to date gave `unknown`, a task name such as `functionalTests` did not count, and the second Go run had no line that announces it.

All six gates passed after the last edit.

regression: none, this change fixes no fault.
