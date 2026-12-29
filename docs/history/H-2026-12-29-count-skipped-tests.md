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

`contract.mk` calls the new script `skipped-tests.sh` after `test`, `integration`, and `pod-test`. The outputs in the test file come from real runs of unittest, pytest, `node --test`, Vitest, Jest, bats, and `go test -v`. The count was the same under mawk, gawk, original-awk, and BusyBox awk. The Gradle count was tested with a JUnit file that the test writes, not with a real Gradle run. The Go template now runs `go test -v`, because `go test` without `-v` hides a skipped test. A Go project that has its Makefile already sees `unknown` until it adds `-v`.

## Review

Not invoked yet.
