---
id: H-2026-12-28-language-target-in-shared-text
title: A shared text names no target of one language skill
status: started
adrs: [R-111]
skills: [r-record, r-develop, r-python, r-review]
roadmap: []
proposals: []
---

# A shared text names no target of one language skill

## Plan

`r-plan` was not invoked. The update to v0.47.0 failed in three projects without `r-node`. `ports.md` named `make dev`, which only `r-node` defines, so `check-docs` stopped `make test`.

## Develop

`ports.md` names the dev server without the target. A new test of [R-111](../requirements/project-setup.md#r-111) runs `check-docs` on this collection five times, each time without one language skill. It failed before the correction and passes after it.

## Review

`make gates` passed. security, privacy, ux-ui-design, api-design, observability, performance: one sentence and one test changed.

## Release

Not invoked yet.
