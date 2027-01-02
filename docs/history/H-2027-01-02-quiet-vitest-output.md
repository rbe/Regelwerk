---
id: H-2027-01-02-quiet-vitest-output
title: Quiet output of Vitest
adrs: [R-2027-01-02-x2y, R-155]
skills: [r-plan, r-develop, r-review, r-node, r-python]
roadmap: []
proposals: []
---

# Quiet output of Vitest

## Plan

The Vitest commands of `r-node` print only failed tests and the totals, and they write every test and the coverage of each file to files. Out of scope: other test runners, the general output of CI, and the Makefiles of the projects, which follow after the release.

- size: normal, because the change touches more than 50 lines and no dependency, workflow, or stored data.
- boundary: `node.mk` owns the arguments of Vitest, and a project only names the recipe or adds the argument variables to its own command.
- Question: does the full output stay available? Owner: "agents can look into log files if needed", 2027-01-02. The JUnit report and `coverage-summary.json` hold it, and CI already uploads both folders.
- Declined: `LOG_QUIET=1` in CI, because the log of a failed job would then end after 40 lines or hold every passed test again.
- security: no listener, no secret, no new input.
- privacy: the report holds the console output of tests, which the job log showed before.
- ux-ui-design: no screen.
- api-design: three new Make variables, `VITEST_TEST`, `VITEST_ARGS`, and `VITEST_REPORT`. `VITEST_COVERAGE_ARGS` now has a default, and the value of a project still wins.
- observability: a failed test prints its name, its error, and its console output.
- performance: the claim is a shorter log. The CI logs of the projects show it after the release.

## Develop

`node.mk` has the recipe `VITEST_TEST` and the arguments `VITEST_ARGS` and `VITEST_COVERAGE_ARGS`. `VITEST_COVERAGE` and the default of `test-changed` use them. `references/coverage.md` names the two files with the details. `r-review` runs the gates.

- python: the language skill for the test files.
- node: the language skill for `node.mk` and its reference.
- Trial on a real project with 895 tests: the output of the test run with coverage was 32,086 bytes before. With `VITEST_TEST` and `VITEST_COVERAGE` it is below 1,200 bytes for each run.
- Decided: `VITEST_TEST` runs without coverage, because `make coverage` runs the same tests with coverage. If wrong: a project adds `--coverage` to its own command.

## Review

Not invoked yet.
