---
id: H-2026-12-29-check-targets-focus-unused-code
title: Check click targets, dialog focus, and unused code
adrs: [R-30, R-2026-12-29-r5m]
skills: [r-develop, r-review, r-record, r-ux-ui-design]
roadmap: []
proposals: []
---

# Check click targets, dialog focus, and unused code

## Plan

`r-plan` was not invoked, because the owner accepted two small additions on 29 December 2026. The scope: `r-ux-ui-design` checks a minimum size of 24 pixels for click targets and keyboard focus that stays inside an open modal dialog. `r-develop` checks dynamic imports, names in strings, and users outside the repository before it deletes unused code. Out of scope: a release.

## Develop

The checks extend the numbers 2 and 8 of `r-ux-ui-design`, so no number moves. The size follows the success criterion 2.5.8 of WCAG 2.2, and the check points to its exceptions. The rule that the keyboard can close the dialog follows 2.1.2. Check 2 already asks for level AA. `R-30` says that no row repeats a check of a subskill, so only the rule of `r-develop` got a row.

## Review

The change adds rule text and one test, and no program.

- security: does not apply, the change has no listener, secret, input, or command.
- privacy: does not apply, the change has no personal data.
- ux-ui-design: does not apply, the change has no screen.
- api-design: does not apply, the change has no route and no export.
- observability: does not apply, the change starts no program and prints no message.
- performance: does not apply, the change reads no data.

An independent agent read the change and found four small points. The check named two of the five exceptions of the size and described one of them too loosely. The test did not prove the whole row, and two sentences were too long. All are fixed. A new agent read the fixes once and found three small faults in the documents, which are fixed too.

regression: none. The change adds rules and removes none.
