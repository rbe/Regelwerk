---
id: H-2026-12-29-correct-four-skills
title: Correct four sentences in the skills
adrs: []
skills: [r-develop, r-review]
roadmap: []
proposals: []
---

# Correct four sentences in the skills

## Plan

A quality review of the skills found four sentences that are false or contradict another rule. The owner asked for the fix, so `r-plan` was not invoked.

## Develop

- `r-github-pipeline` said that it ships no shell script, but it ships `scripts/merge-check.sh`. The sentence is gone.
- `r-onboard` read the checked-out branch as the default branch. It now asks the remote `origin`.
- `r-privacy` sent each text from outside the code to the log, also personal data. The log now gets only an error name that the code gives when the text can hold personal data.
- `r-plan` said to implement a choice, but `r-develop` does that. It now says to choose the smallest design and go on.

Only skill text changed, so no language skill applies.

## Review

- security: does not apply, no code and no input.
- privacy: the new check 4 agrees with checks 1 and 5 of the same skill.
- ux-ui-design: does not apply, no screen.
- api-design: does not apply, no route.
- observability: does not apply, no program. `r-privacy` still owns personal data in logs.
- performance: does not apply, no code.
- Gates: editorconfig, format, lint, test, integration, and coverage passed.
- Findings, fixed: `r-onboard` did not cover an empty remote, `r-plan` named an option that did not exist yet, and `r-privacy` did not say who names the error.
- Left alone: `r-api-design` says that the detail of a 5xx error goes to the log. `r-privacy` limits that detail.

regression: none, only skill text changes.
