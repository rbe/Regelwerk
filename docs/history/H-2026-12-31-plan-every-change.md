---
id: H-2026-12-31-plan-every-change
title: Plan every change before the code
adrs: [R-2026-12-31-ekk, R-59, R-49, R-7, R-30, R-2026-12-30-7vr, R-2026-12-29-fv2, R-2026-12-28-26e, R-108, R-2026-12-29-2g7, R-2026-12-30-cfq]
skills: [r-plan, r-develop, r-review, r-record, r-shell, r-python, r-security]
roadmap: []
proposals: []
---

# Plan every change before the code

## Plan

Every request for a change gets a plan before the first edit, also when the owner names the file or the solution. The size of the change decides how much is planned. Out of scope: a hook that refuses an edit without a plan, which the owner did not choose, a release, and the entry files of the projects.

- The finding: since 22 December 2026, 67 of 103 closed tasks ran without `r-plan`, and 28 of 59 measured ones were larger than a small change. The entry file sends a request that names a source file to `r-develop`, whatever its size. No gate looks for a plan.
- The owner chose on 31 December 2026: "Plan by size, and review large plans". Small: two lines. Normal: a full plan, with questions only where the answer is open. Large or risky: a fresh agent reads the plan before any code. `make merge-check` waits if the plan is missing.
- size: large, because it changes the start of every task in each project and what `make merge-check` accepts.
- boundary: `r-plan` alone owns the sizes and the depth of a plan. `rules.md` holds the one sentence on the start, so each project gets it with the skills. `r-develop` starts only from a plan. `r-review` counts the finished change and compares it with the planned size. `r-record` owns the form of the Plan section, and `merge-check.sh` reads its lines.
- `r-plan` decides the size first. The limits and the list of parts that are never small move from `r-review` to `r-plan`. An unsure case takes the larger size.
- Small: the scope and the line `size:`, and no question. If a question is open, the change is normal.
- Normal: every step, and the line `boundary:`. The agent takes the answers from the request, the code, and the board, and asks only for the rest.
- Large: a choice that is expensive to reverse, a deletion or conversion of stored data, a new part of the system, or more than 20 files. `r-reviewer` reads the plan once before the first edit, and the section gets the line `plan review:`.
- A fault: `r-plan` first finds the cause with steps 1 and 2 of the mode `fault`. If the fault does not appear, there is no history file.
- If a change outgrows its plan, `r-develop` or `r-review` goes to `r-plan`, which changes the open Plan section. No second file is created.
- `make merge-check` waits when a line is missing that the size needs, and when the task is larger than its size. It counts from the last earlier close on the branch, so a second small task on one branch is still small.
- An entry file with the old sentence: `rules.md` says that its own sentence replaces it, and `r-develop` sends a task with no plan to `r-plan`.
- `r-component-upgrade` keeps its own steps and writes the Plan section before it changes the pin. `r-onboard` writes no history file.
- `make agent-test` gets a sixth case: a request that names a file and a solution must leave a Plan section with a size and a boundary.
- Rules that change: [R-59](../requirements/develop.md#r-59), [R-49](../requirements/plan.md#r-49), [R-7](../requirements/plan.md#r-7), [R-2026-12-30-cfq](../requirements/develop.md#r-2026-12-30-cfq), [R-30](../requirements/plan.md#r-30), [R-2026-12-30-7vr](../requirements/plan.md#r-2026-12-30-7vr), [R-2026-12-29-fv2](../requirements/review.md#r-2026-12-29-fv2), [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-108](../requirements/collection.md#r-108), and [R-2026-12-29-2g7](../requirements/collection.md#r-2026-12-29-2g7). The new row is [R-2026-12-31-ekk](../requirements/plan.md#r-2026-12-31-ekk).
- plan review: `r-reviewer` found ten points, and all changed the plan. The most important: the size counts for each task and not for the branch, a fault gets its plan after its cause, the lines are checked before the close, the touched rules are named, and no new agent file is needed.
- Declined: the start rule only in the entry file, because each project owns its copy and an update of the skills does not reach it.
- Declined: an agent of its own for the plan, because `r-reviewer` has the model and the limits already.

## Develop

The skills, `rules.md`, the templates, the agent `r-reviewer`, and `merge-check.sh` follow the plan. The tests of `merge-check` cover each missing line, the three limits at their edge, and a second task on one branch. README, the rows, the glossary, and three diagrams say the same. shell: `merge-check.sh`. python: the tests.

- Decided: a change with more than 20 files is large, because the owner gave no number. If wrong: a wide rename costs one more read of the plan, or a wide change gets none.
- Decided: a finished task that is larger than its plan waits for the owner, because a plan that nobody compares is only text. If wrong: a pull request waits that could merge.
- Decided: the rule in `rules.md` replaces the old sentence in the entry files, because the projects then need no change with the update. If wrong: an agent reads two sentences until the projects drop the old one.

## Review

`make gates` passed: editorconfig, format, lint, test with 692 tests and no skipped test, integration, which has no entry here, and coverage. `r-reviewer` read the change and found ten faults, all fixed. A second read confirmed the fixes and found four small faults, which are fixed too. The most important: an earlier task of a branch escaped the check, a change that became large later had no way to its plan review, and the review and the script counted a moved file differently.

- security: read by its agent, no finding. `merge-check.sh` reads history files of the branch and runs only Git and text tools.
- privacy, ux-ui-design, api-design, observability: no personal data, screen, route, or log line changes.
- performance: a few more Git calls in one target that runs once for a task.
- plan: proven: `make merge-check` waits when a line is missing, by `test_a_plan_without_the_lines_of_its_size_waits`.
- plan: proven: the limits hold at their edge, by `test_a_change_that_outgrew_its_plan_waits`.
- plan: proven: each task of a branch counts alone, by `test_only_the_newest_task_of_the_branch_counts_for_its_size` and `test_an_earlier_task_of_the_branch_needs_its_plan_too`.
- plan: proven: the script and `r-plan` name the same limits, by `test_the_check_and_the_skill_name_the_same_limits`.
- plan: proven: a fault gets its cause before its plan, by `test_a_fix_starts_with_the_cause`.
- plan: proven: `r-reviewer` reads a large plan, by `test_the_reviewer_also_reads_the_plan_of_a_large_change`.
- plan: proven: the general rules hold the start of a change within their word limit, by `test_the_entry_file_its_template_and_the_rules_stay_within_their_word_limits`.
- plan: proven: `r-develop`, `r-review`, and `r-component-upgrade` follow the plan, in the text of their `SKILL.md`.
- plan: proven: the sixth case of `make agent-test` judges a plan with and without the lines, by `test_wrong_work_fails_its_case_with_the_reason`.

regression: none, this change fixes no fault.

Not run: `make agent-test`, because only the owner starts it. So no real agent has shown yet that it follows the new start. Left alone: the old sentence in the entry files of the projects.
