---
id: H-2026-12-29-fit-review-to-change
title: Fit the review to the change, check the scope, and add short rules
adrs: [R-2026-12-29-fv2, R-2026-12-29-tjb, R-47, R-49, R-14, R-26, R-108]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# Fit the review to the change, check the scope, and add short rules

## Plan

`r-plan` was not invoked, because the owner asked on 29 December 2026 to build ideas 4, 8, and 10 of a report that he read. The scope is these three ideas. `r-review` starts no check agent for a small change. `r-review` compares the diff with the agreed scope, and a new session of `r-reviewer` reads the fixes once. Six skills and the general rules get one short rule or two each. Out of scope: the six gates, the merge check, and every makefile.

The agent chose three points that the ideas left open. A small change has at most 3 files and at most 50 changed lines outside `docs/`. `r-reviewer` also reads a small change, because it found 6 points in the change of 4 sentences of pull request 187. The second read runs once, so the review ends.

## Develop

`r-review` has two new steps, step 1 for the commit and the size and step 4 for the second read. The other step numbers moved by one or two, so the check agents and one requirement row name the new numbers. The commit comes first because the agents read `git diff <base>...HEAD`, which does not show a change that is not committed. `r-plan` now writes the sentence of the slice into the Plan section, because the scope check reads it there. The change has only documents, so it has no unit test. `r-review` runs the gates.

## Review

python: no Python file changed. shell: one comment in `host-targets.sh`. security, privacy, ux-ui-design, api-design, observability, performance: not applicable, because the change has only text of skills and no program behaviour. The new rules went through the reviewer.

`r-reviewer` returned 10 findings, and all were fixed. The main ones: access control was missing in the list of changes that are never small, nothing recorded the scope when `r-plan` did not run, and the second read had no form of answer. The second read found 1 finding half fixed and 4 small faults, and these are fixed. The first run of the gates failed, because `rules.md` had 7 words more than its limit of 870. The lint rule is now shorter.

All six gates passed after the last edit. Left alone: two `shellcheck disable` lines in `merge-check.sh` have no reason yet. That file waits for the owner, so the reason comes with the next change of that file.

No agent run measured how the new steps change a review.

regression: none, this change fixes no fault.
