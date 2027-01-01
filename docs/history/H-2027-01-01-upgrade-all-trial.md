---
id: H-2027-01-01-upgrade-all-trial
title: What the first real run of r-upgrade-all showed
adrs: [R-2027-01-01-ayt, R-104]
skills: [r-plan, r-develop, r-python, r-review, r-record]
roadmap: []
proposals: []
---

# What the first real run of r-upgrade-all showed

## Plan

The skills `r-upgrade-all` and `r-component-upgrade` and the Go reference get the answers that the first real run on a project had to find on its own. Out of scope: a release, and a new version of any pin of this collection.

- size: normal, because four files change and they are instructions for an agent.
- boundary: `r-upgrade-all` owns the list, the targets, and the order. `r-component-upgrade` owns the checks of one component. `upgrade.md` of `r-go` holds the facts of Go.

Points of the plan:

1. A check that cannot run on the machine has its result from CI.
2. A package with no pin and the open pull requests of an update bot are in the report.
3. A major update of a runtime comes first, so the small updates stay in one pull request and no version is blocked.
4. An extended support for an old release is no LTS line.
5. A test may follow a new interface in a major update, and its assertions stay.
6. A program with a screen or an output is compared, old against new.
7. The Go reference names the `go` line, the final image that is a distribution, and the Go version that a module needs.

Security, privacy, design, API, observability, and performance: not touched, because only instructions for an agent change.

## Develop

Skill used: r-python for the tests. The run on a product repository updated every component in four pull requests, and each was merged. It met seven cases that the text did not answer. The text answers them now.

- Failed: small updates first, then the runtime. The old runtime blocked the newest version of four libraries, so a second pull request with small updates would be needed. Now a major update of a runtime comes first.
- Decided: nothing without the owner that changes a row. The small updates stay in one pull request, as the owner chose.

## Review

- security: a push of the branch before the review shows the diff to CI only, as every push does.
- privacy: not touched.
- ux-ui-design: not touched.
- api-design: not touched.
- observability: not touched.
- performance: not touched.
- finding, fixed: a check in CI needs a commit, and the text did not say when to commit.
- finding, fixed: a second pull request with small updates did not fit the row.
- finding, fixed: a version that the runtime blocks had no mark.
- finding, fixed: two rules about a changed test contradicted each other.
- finding, fixed: the report had no part for the pull requests of a bot.
- finding, fixed: one sentence had 27 words, and one test line had the id of another row.
- finding, fixed: the run could end before the small updates, and a new runtime did not lead to a new look at the marks.
- gates: all six passed. Skipped tests: 0.
- plan: proven: the result from CI, by `test_upgrade_all_handles_what_a_real_run_met`.
- plan: proven: the package with no pin and the pull requests of a bot, by the same test.
- plan: proven: the runtime first, by the same test.
- plan: proven: the extended support, by the same test.
- plan: proven: the test in a major update, by the same test.
- plan: proven: the comparison of the programs, by `test_component_upgrade_compares_the_old_and_the_new_program`.
- plan: proven: the Go reference, by the file `skills/r-go/references/upgrade.md`. The command for the Go version of a module ran and printed 1.24.0 for a known module.
- same rule: [R-2027-01-01-ayt](../requirements/upgrade-all.md#r-2027-01-01-ayt): the order, the marks, and the report are more exact, and the target, the one pull request, and the skip stay.
- same rule: [R-104](../requirements/component-upgrade.md#r-104): the comparison is one more detail of the check after the update.
- regression: none, this change fixes no fault of a program.
- left alone: the default `GO_IMAGE` of `go.mk` names Go 1.25. An update of this collection is its own run.
