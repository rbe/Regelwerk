---
id: H-2027-01-02-fewer-runs-and-tokens
title: The stages read, run, and ask each thing once
adrs: [R-2027-01-02-3ba, R-2027-01-02-4n4, R-2027-01-02-8xf, R-2027-01-02-ryy, R-2027-01-02-zuj]
skills: [r-plan, r-develop, r-review, r-record, r-python, r-shell, r-node, r-github-pipeline, r-project-setup]
roadmap: []
proposals: []
---

# The stages read, run, and ask each thing once

## Plan

A change passes the stages, the gates, and CI with each rule read once, each test run once, and each question asked once.

Out of scope: the six check skills become no single skill, CI prints no less, and the Makefiles of the projects follow after the release.

The owner read a review with numbered proposals, and answered: "Yes, fix P20-P26, P30, P31, P32-P37". P31 and P37 change no file of this repository. The points:

- P20: `r-plan` writes a line `rules:` with the ids that the change touches. `r-develop` and `r-review` read these ids and no index again.
- P21: CI on the default branch skips build, test, and docs when the merge commit has the same files as the merged branch, and the push run of that branch passed. `setup` still runs, because only the default branch can save a cache for every branch. With `AUTO_PUBLISH`, every job runs after a merge.
- P22: `r-review` runs `make merge-check` once, pushes once, and `r-release` in the same session goes on with the merge.
- P23: a check agent starts only when the plan or the diff says that its check applies.
- P24: `make test` writes the coverage too, and `make coverage` runs the tests again only after a file changed.
- P25: `r-review` reads a workflow only when the diff touches one. `make workflow-check` compares it with the template.
- P26: a raised version number alone is no reason to invoke `r-github-pipeline`.
- P30: a general rule says how to wait for a long target.
- P32: a line `api change:` of the Plan section with the words of the owner covers the OpenAPI file that it names.
- P33: `make merge-check` accepts a new file that no coverage report can name: only types, a shell script that a new test line names, or a path of `MERGE_UNMEASURED_FILES`.
- P34: the checks of `r-review` that need no gate result come before `make gates`.
- P35: each project allows `make` and reading Git commands in `.claude/settings.json`.
- P36: small updates of one request share one pull request.

Questions that the code answered:

- P25, compare in a gate? No. `docs/pipeline-rules.md` of a project may hold a divergence of `ci.yml`, and a gate would refuse it.
- P35, how does it reach a project? `make workflow-sync` calls a new target `agent-permissions`, because the nightly update already runs `workflow-sync` with the new version. It only adds entries. A `deny` or `ask` entry of the project wins over them.
- P24, which languages? Node, Vitest, and the two Python runners. Gradle reuses its results already. Go, Swift, and kcov run each package or file alone for the map, so `make test` does not become that run.
- P21 in this repository: `ci-status`, `ci-log`, and `ci-scope` move from `sdlc.mk` to `ci.mk`, which the Makefile of this repository includes too.

- size: large, because the change touches more than 20 files.
- boundary: each rule stays with its one owner. `rules.md` and the stage skills hold the steps, `ci.mk` decides what CI skips, `contract.mk` owns the macros for one test run and the language makefiles use them, and `merge-check.sh` only reads Git and the files of the gates. A project sets variables and copies no recipe.
- rules: [R-2027-01-02-3ba](../requirements/plan.md#r-2027-01-02-3ba), [R-2027-01-02-4n4](../requirements/project-setup.md#r-2027-01-02-4n4), [R-2027-01-02-8xf](../requirements/github-pipeline.md#r-2027-01-02-8xf), [R-2027-01-02-ryy](../requirements/release.md#r-2027-01-02-ryy), [R-2027-01-02-zuj](../requirements/project-setup.md#r-2027-01-02-zuj), [R-2](../requirements/project-setup.md#r-2), [R-8](../requirements/develop.md#r-8), [R-12](../requirements/project-setup.md#r-12), [R-26](../requirements/record.md#r-26), [R-48](../requirements/review.md#r-48), [R-57](../requirements/release.md#r-57), [R-76](../requirements/project-setup.md#r-76), [R-94](../requirements/github-pipeline.md#r-94), [R-99](../requirements/github-pipeline.md#r-99), [R-104](../requirements/component-upgrade.md#r-104), [R-108](../requirements/collection.md#r-108), [R-123](../requirements/github-pipeline.md#r-123), [R-124](../requirements/collection.md#r-124), [R-127](../requirements/project-setup.md#r-127), [R-155](../requirements/project-report.md#r-155), [R-162](../requirements/review.md#r-162), [R-176](../requirements/github-pipeline.md#r-176), [R-183](../requirements/github-pipeline.md#r-183), [R-205](../requirements/collection.md#r-205), [R-2026-12-13-jvt](../requirements/project-report.md#r-2026-12-13-jvt), [R-2026-12-13-pms](../requirements/github-pipeline.md#r-2026-12-13-pms), [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-2026-12-29-9d8](../requirements/project-setup.md#r-2026-12-29-9d8), [R-2026-12-29-fv2](../requirements/review.md#r-2026-12-29-fv2), [R-2026-12-29-tjb](../requirements/review.md#r-2026-12-29-tjb), [R-2026-12-31-avh](../requirements/record.md#r-2026-12-31-avh), [R-2027-01-02-x2y](../requirements/node.md#r-2027-01-02-x2y).
- rule change: [R-8](../requirements/develop.md#r-8), [R-104](../requirements/component-upgrade.md#r-104), [R-123](../requirements/github-pipeline.md#r-123), [R-162](../requirements/review.md#r-162), [R-183](../requirements/github-pipeline.md#r-183), [R-2026-12-13-jvt](../requirements/project-report.md#r-2026-12-13-jvt), [R-2026-12-13-pms](../requirements/github-pipeline.md#r-2026-12-13-pms), [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-2026-12-29-fv2](../requirements/review.md#r-2026-12-29-fv2): "Yes, fix P20-P26, P30, P31, P32-P37", 2027-01-02.
- security: P32 loosens the merge check and P35 the questions of the agent, both by the choice of the owner. `make` can also publish and merge, so the skills still ask the owner for these. No secret, no listener.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: new Make targets `workflow-check` and `agent-permissions`, new variables `MERGE_UNMEASURED_FILES`, `VITEST_RUN`, `NODE_TEST_RUN`, `NODE_TEST`, `PYTHON_TEST_RUN`, `PYTHON_TEST`, and `CI_EVENT`, new macros `COVERED_RUN` and `COVERED_ONCE`, and a new output `tested`. The output `board-only` of `ci-scope` and the old variables keep their meaning, except `VITEST_TEST`: it now runs with coverage, so it needs the coverage package.
- observability: `ci-scope` and `coverage` say why they skip a run.
- performance: 149 of 192 runs on the default branches of six projects tested files that had passed on the branch. In two projects the tests ran twice, in 145 and 498 seconds.

- plan review: `r-reviewer` found 10 points, and the plan changed for all of them. Examples: the release tag of this repository still runs after a skipped test, a Python run with no test fails, each report has its own stamp, and the new variables are guarded by `merge-check`.

## Develop

- P20, P22, P23, P25, P26, P30, P34, and P36 are text in the skills and their rows. P21 is `ci.mk`, the template, and the workflow of this repository. P24 is `contract.mk`, `node.mk`, `python.mk`, and `test-run-id.sh`. P32 and P33 are `merge-check.sh`. P35 is `agent_permissions.py`.
- Decided: `workflow-check` is no gate, because a project may record a divergence of its workflow. It can change later.
- Decided: `agent-permissions` adds no `ask` entry for a target that publishes or merges. A project can add one, and it wins.
- Decided: the docs job skips too after a tested merge, because the run of the branch holds the docs.
- Decided: the command of a test run is part of its id, so another command in the Makefile runs the tests again.
- Tests: `test_covered_tests.py`, `test_tested_merge.py`, and `test_agent_permissions.py` are new. `test_merge_check.py`, `test_workflow_sync.py`, `test_vitest_output.py`, `test_ci_template.py`, and `test_project_report.py` changed.
- Decided: in this repository, the steps of the job `test` skip also for a push that changes only board files after a passed run, as in the projects.
- Decided: `git diff`, `git log`, and `git show` get no entry, because `--output` writes a file.
- Decided: `MERGE_HOLD_FILES` of this repository also holds the files that decide which tests run again and what the agent may do without a question.
- `r-review` runs the gates.

## Review

- security: `r-security-check` found 6 points, all fixed or stated. `merge-check` no longer takes code after a comment for types, a changed `TEST_RUN` waits, and `git diff`, `git log`, and `git show` get no entry. The entry for `make` in effect allows every command, and the owner gets this fact with the pull request.
- privacy: no personal data in the diff. The plan says the same.
- ux-ui-design: no screen. The plan says the same.
- api-design: `r-api-design-check` found 2 points. A failure before `&&` counts again, and the plan and `coverage.md` say that `VITEST_TEST` needs the coverage package.
- observability: `ci-scope`, `make coverage`, `workflow-check`, and `agent-permissions` print what they did or skipped, and why.
- performance: no timing of this repository is claimed. The numbers in the plan count runs and name their projects.
- `r-reviewer` read the diff and found 11 points. All are fixed. A second read of the fixes found them removed and named 4 small text points, which are fixed too.
- Methods, names, and pattern: each macro and function does one thing, and the boundary of the plan holds.
- Gates: `make gates` passed all six gates in Podman. No test was skipped. `make test` took 119 seconds, and `make coverage` used that run again and took 22 seconds. `integration` has no test here.
- plan: proven: P20, one list of rules, `test_each_stage_uses_the_line_rules_of_the_plan`.
- plan: proven: P21, no second test of a merged branch, `test_tested_merge.py` and `CiScopeRecipeTest`.
- plan: proven: P22, one merge-check and one push, text in `skills/r-review/SKILL.md` and `skills/r-release/SKILL.md`.
- plan: proven: P23, only the checks that apply, `test_review_runs_every_check_that_needs_no_gate_before_the_gates`.
- plan: proven: P24, one test run, `test_covered_tests.py` and `test_vitest_output.py`.
- plan: proven: P25, `make workflow-check`, `test_workflow_sync.py`.
- plan: proven: P26, a raised version alone, text in `skills/r-release/SKILL.md`.
- plan: proven: P30, waiting for a long target, text in `skills/r-project-setup/rules.md`.
- plan: proven: P32, the line `api change:`, `test_merge_check.py`.
- plan: proven: P33, files without a report, `test_merge_check.py`.
- plan: proven: P34, checks before the gates, `test_review_runs_every_check_that_needs_no_gate_before_the_gates`.
- plan: proven: P35, permissions, `test_agent_permissions.py`.
- plan: proven: P36, small updates together, `test_upgrade_skills_update_one_component_with_a_baseline`.
- Left alone: the Makefiles of the projects. A project with its own test commands changes them after the release. GNU Make 3.81 and the macOS shell were not run.
- regression: none, this change fixes no fault.
