---
id: H-2027-01-02-registered-targets
title: The agent runs only registered Make targets without a question
adrs: [R-2027-01-02-zuj]
skills: [r-plan, r-develop, r-review, r-record, r-python, r-project-setup, r-security]
roadmap: []
proposals: []
---

# The agent runs only registered Make targets without a question

## Plan

`make agent-permissions` allows a list of exact `make` commands instead of every `make` command. Out of scope: what a registered target itself runs.

The owner asked: "Can we allow to execute only already registered Make targets, so Claude cannot in effect execute any command?" This corrects a row of the same pull request, which no release holds yet.

- size: normal, because the change sets what an agent may do without a question.
- boundary: `agent_permissions.py` owns the list, and the Makefile of a project adds names in `AGENT_TARGETS`. Nothing else writes `permissions.allow`.
- rules: [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-2027-01-02-zuj](../requirements/project-setup.md#r-2027-01-02-zuj), [R-183](../requirements/github-pipeline.md#r-183), [R-124](../requirements/collection.md#r-124).
- rule change: [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-2027-01-02-zuj](../requirements/project-setup.md#r-2027-01-02-zuj): "Can we allow to execute only already registered Make targets, so Claude cannot in effect execute any command?", 2027-01-02.
- security: an entry has no wildcard, because Make expands a function such as `shell` in the value of a variable.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: a new optional variable `AGENT_TARGETS`.
- observability: the target names a wrong entry and changes nothing.
- performance: no measured path.

## Develop

- Decided: no guard hook checks the variables. An exact entry needs no code, and an unknown command falls back to the question.
- Decided: `make req ID=<ids>` asks, because its value is free text.
- Decided: `pull-request` and `pull-request-merge` are registered, because the owner approves each merge for which CI and `merge-check` pass.
- Decided: a change of `AGENT_TARGETS` waits for the owner, because the next update turns it into a permission.
- Tests: new tests in `test_agent_permissions.py`, and `AGENT_TARGETS` in `test_merge_check.py`.

## Review

- security: `r-reviewer` ran the checks. It found that an agent could register a target without the owner. `merge-check` now holds that change, and a test shows it.
- privacy: no personal data in the diff. The plan says the same.
- ux-ui-design: no screen. The plan says the same.
- api-design: `AGENT_TARGETS` is optional and empty by default.
- observability: the target names a refused name and an entry with a wildcard.
- performance: no measured path. The plan says the same.
- `r-reviewer` found 7 points, and 3 more in a second read of the fixes. All 10 are fixed. The last 3 fixes had no further independent read.
- The branch then took main with `make branch-protection`. That target is now refused in `AGENT_TARGETS`, which no test names.
- Gates: `make gates` passed on the merged content in Podman. No test was skipped. `integration` has no test here.
- plan: proven: only exact commands are allowed, `test_each_make_entry_is_one_exact_command`.
- plan: proven: a project registers its targets, `test_a_project_registers_its_own_targets`.
- plan: proven: a wrong name changes nothing, `test_a_name_that_is_no_target_or_always_asks_stops`.
- Left alone: an agent can edit a makefile or a test and run a registered target. The permission syntax was not tested in a live session.
- regression: none, this change fixes no fault.
