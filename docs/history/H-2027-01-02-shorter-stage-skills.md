---
id: H-2027-01-02-shorter-stage-skills
title: Shorter stage skills
adrs: [R-2, R-162, R-169, R-94]
skills: [r-plan, r-develop, r-review, r-skills-review, r-python]
roadmap: []
proposals: []
---

# Shorter stage skills

## Plan

The four stage skills state each rule once, and a text for a rare case stands in a reference file. Out of scope: a change of what a rule says, the other skills, and the requirement rows.

- size: normal, because the change touches more than 3 files and changes no rule in force.
- boundary: the owner rule of `r-skills-review` says which place keeps a rule. The stage skill keeps a pointer.
- Question: may a rule go? The owner asked to shorten what repeats, so no rule goes.
- security, privacy, ux-ui-design, api-design, observability, performance: no code of a program changes.

## Develop

`r-skills-review` ran on the four stage skills. The repeats that it found now stand at their owner only: the list of the gates, the form of the line `rule change:`, the read of the requirement index, and the start of a publish. The steps of an incident moved to `references/incident.md` of `r-review`, and the block `Temporary` to `references/other-repositories.md` of `r-develop`.

- The four files went from 30,301 to 28,378 bytes, 6 percent less. Most of their growth since December is new rules, and not repeated text, so more needs the removal of rules.
- python: the language skill for the test file.
- Decided: two tests read the new place of a text, because the text moved. If wrong: the old place can come back without a change of a rule.

## Review

- security, privacy, ux-ui-design, api-design, observability, performance: do not apply, because only the text of skills and two tests change.
- Findings of the reviewer, all corrected: one lost sentence on `make test`, one lost pointer to close mode, three sentences with a changed meaning, one imprecise pointer, one unclear word, and two tests that read the old place.
- gates: editorconfig, format, lint, test, integration, and coverage passed. `test` skipped 0 tests. `integration` says unknown, because this repository has no integration entry.
- plan: proven: each rule that left a stage skill stands at its owner, `git diff` read against `rules.md` and the references of `r-record`, `r-project-setup`, and `r-github-pipeline`.
- plan: proven: the rare texts stand in reference files that their skills name, skills/r-project-report/scripts/test_project_report.py.
- regression: none, this change fixes no fault.
- Left alone: the requirement rows, because no rule changes.
