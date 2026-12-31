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
- Decided: `rules.md` may grow to 1050 words, because every session must read this rule. The unit test for the word limit of R-76 now holds 1050. If wrong: each session reads about 45 words more.

## Review

Not invoked yet.
