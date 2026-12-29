---
id: H-2026-12-29-pin-actions-by-commit
title: Name each GitHub Action by its commit
adrs: [R-2026-12-29-9m9, R-104]
skills: [r-develop, r-review, r-record, r-github-pipeline, r-component-upgrade, r-shell, r-python]
roadmap: []
proposals: []
---

# Name each GitHub Action by its commit

## Plan

`r-plan` was not invoked, because the owner asked on 29 December 2026 to build idea 3 of a report. The scope of this slice is its second part: the workflow template names each GitHub Action by its commit. The slice also adds the reason to two lint comments of `merge-check.sh`, which the rule on lint comments asks for. Out of scope: a newer version of an action, and a job that looks for new versions.

## Develop

`git ls-remote` read the commits. Each one was the commit of the newest tag of the major version that the template named before, so the same code runs as before.

## Review

checks: r-security ran in the independent read. The actions run at the same commits as before, and the change adds no secret, no input, and no listener. The other checks do not apply, because the change has no screen, no API, and no personal data.

An independent agent read the change and compared each commit with its tag. It found two points in `r-component-upgrade`, and both are fixed: the search for a pin left out the workflow files, and the pattern of the tag also matched a later version. A new agent read the fixes once and found that step 6 named only one place of a pin. That is fixed too.

regression: none. The same code of each action runs as before, and the two lint comments change no command.
