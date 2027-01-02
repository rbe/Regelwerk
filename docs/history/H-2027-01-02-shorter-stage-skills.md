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

- The four files went from 30,301 to 28,344 bytes, 6 percent less. Most of their growth since December is new rules, and not repeated text, so more needs the removal of rules.
- python: the language skill for the test file.
- Decided: two tests read the new place of a text, because the text moved. If wrong: the old place can come back without a change of a rule.

## Review

Not invoked yet.
