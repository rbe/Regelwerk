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
- Question: does the full output stay available? Owner: "agents can look into log files if needed", 2027-01-02. The JUnit report and `coverage-summary.json` hold it. CI uploads each `build/test-results` and the `build/coverage` of the root.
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
- Trial with a passed, a skipped, and a failed test on Vitest 5.1.2: the terminal showed the name, the error, and the console output of the failed test only. `vitest.xml` held the console output of all tests. Without a failure, the terminal showed only the totals.
- Decided: `VITEST_TEST` runs without coverage, because `make coverage` runs the same tests with coverage. If wrong: a project adds `--coverage` to its own command.

## Review

- security: no secret, no listener, and no command from an input in the diff.
- privacy: the console output of a test goes from the job log to an artifact that CI keeps for one day. Fixtures hold no personal data.
- ux-ui-design: does not apply, no screen changes.
- api-design: does not apply to Make variables. A project value of `VITEST_COVERAGE_ARGS` still wins.
- observability: one low finding, a failed run does not name the files. Not changed: Vitest itself prints `JUNIT report written to <path>` also after a failure, seen in the trial.
- performance: the trial gives the numbers, and no hot path changes.
- Findings of the reviewer, all corrected: the upload path of the coverage below the root, the base folder of `VITEST_REPORT`, the minimum version and the chained `npm test`, two test names, the fact on the agent reporter, and the overwritten report of `test-changed`.
- The second read found two gaps in the corrected text, on a coverage folder below the root and on `VITEST_COVERAGE` with chained runs. Both are corrected.
- gates: editorconfig, format, lint, test, integration, and coverage passed. `test` skipped 0 tests. `integration` says unknown, because this repository has no integration entry.
- plan: proven: the recipes pass the quiet reporter and the report file, tests/test_vitest_output.py.
- plan: proven: only failed tests and totals are printed, and the report holds every test, the trial in the Develop section.
- plan: proven: the coverage of each file goes to `coverage-summary.json`, the trial in the Develop section.
- plan: proven: `test-changed` uses the same arguments, tests/test_test_changed.py.
- regression: none, this change fixes no fault.
- Left alone: the Makefiles of the projects. They follow after the release.
