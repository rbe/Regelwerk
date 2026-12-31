---
id: H-2026-12-31-merge-without-asking
title: Merge safe pull requests without a question to the owner
adrs: [R-2026-12-28-26e, R-113]
skills: [r-plan, r-develop, r-review, r-release, r-shell, r-python]
roadmap: []
proposals: []
---

# Merge safe pull requests without a question to the owner

## Plan

Every session knows that the owner approves a merge for which CI and `make merge-check` pass, and `make merge-check` no longer holds a change for a false reason. Out of scope: the other reasons to wait, the merge of Dependabot pull requests, and a planned requirement row, which still waits.

A check of 60 pull requests in ten projects since v0.48.0 showed that agents asked the owner for merges that nothing held, and that three patterns of `merge-check.sh` gave a false reason.

- size: normal, because it changes a public check and more than three files.
- boundary: `merge-check.sh` reads Git and decides, `rules.md` holds the approval, and `r-record` owns the meaning of a low defect.
- Question: does a new roadmap row for a low defect hold a merge? Answer of the owner on 31 December 2026: no. Every other defect still waits.
- security: the check decides who may merge. An unclear diff of an OpenAPI file still waits, and a workflow with `openapi` in its name always waits.
- privacy: no data. ux-ui-design: no screen. api-design: no route. performance: one more Git call for each held OpenAPI file.
- observability: a reason about a line of the Review section shows the correct form of that line.

## Develop

`make merge-check` accepts the line `regression:` in a list, as it already did for `plan:`. It lets an OpenAPI file pass when only its version changed. It no longer takes the text `todo: x` in a string for a skipped test. A new roadmap row of the kind `defect` passes when its frontmatter has `severity: low`. The line `regression:` now counts only in the Review section of the newest history file. `rules.md` has a section on the merge. `r-review` runs `make merge-check` before the close, because a wrong line is easy to correct while the history file is open. `r-shell` and `r-python` applied.

- Decided: a defect that the change itself caused, or that shows a wrong result, is never low, because the owner allowed only small faults. If wrong: a pull request waits that could merge.
- Decided: a row without `severity: low` waits, because an old row or a typing error must not pass. If wrong: the agent adds the line.
- Decided: `rules.md` may grow to 1050 words, because every session must read this rule. The unit test for the word limit of [R-76](../requirements/project-setup.md#r-76) now holds 1050. If wrong: each session reads about 45 words more.

## Review

The six gates passed with `make gates` in Podman: editorconfig, format, lint, test (0 skipped), integration (this repository has none), and coverage (no changed line in a measured file, because the change is a shell script and tests).

- security: no secret and no listener. `r-security-check` found three ways to pass by mistake, and all are closed: a line `version` that is not `info.version`, a defect row with broken frontmatter, and a skip behind a comment. No file name ran a command.
- privacy: no personal data in the change.
- ux-ui-design: no screen changes.
- api-design: no route changes.
- observability: a reason about the lines `plan:` and `regression:` shows the correct form.
- performance: no claim. The check reads each held OpenAPI file twice.
- Findings of `r-reviewer`: ten, fixed, and a second read confirmed each fix. The largest were the three above and a line `regression:` that counted in the Plan section. Its last three remarks are fixed too.
- Method rule, name rule, and pattern: no finding.
- Left alone: a text such as `it('x, todo: y')` still waits, and `{ skip }` with no value still passes, as before. The rule for the agent in `rules.md` has no test, because it is a rule about how to work. `make agent-test` did not run.
- plan: proven: the owner approves in advance each merge that passes, `skills/r-project-setup/rules.md`, section Merge.
- plan: proven: the line `regression:` counts in a list and only in the Review section, `test_the_regression_line_can_stand_in_a_list` and `test_a_regression_line_outside_the_review_section_does_not_count`.
- plan: proven: an OpenAPI file with only a new version passes and every other change waits, `test_an_openapi_file_with_only_a_new_version_passes` and `test_another_line_version_of_an_openapi_file_waits`.
- plan: proven: a text in a string is no skipped test, `test_a_text_with_a_word_for_a_skip_passes`.
- plan: proven: only a low defect passes, `test_only_a_low_defect_passes`.
- plan: proven: a reason shows the correct form of the line, `test_a_review_without_the_regression_line_waits` and `test_a_point_that_is_not_proven_waits`.
- regression: `test_the_regression_line_can_stand_in_a_list`, `test_an_openapi_file_with_only_a_new_version_passes`, `test_a_text_with_a_word_for_a_skip_passes`, and `test_only_a_low_defect_passes` failed on the old code.
