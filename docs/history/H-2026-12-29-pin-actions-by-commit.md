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

Not invoked yet.
