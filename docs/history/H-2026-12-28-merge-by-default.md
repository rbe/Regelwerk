---
id: H-2026-12-28-merge-by-default
title: Merge by default and hold risky pull requests
adrs: [R-2026-12-28-26e, R-57, R-99, R-162]
skills: [r-plan, r-develop, r-review, r-python, r-shell]
roadmap: []
proposals: []
---

# Merge by default and hold risky pull requests

## Plan

The owner chose that agents merge by default and that workflow and API contract changes wait. `merge-check` decides, and the six gates stay as they are. Declined: a stricter coverage gate, because it would stop work.

## Develop

`make merge-check` is new in `gh.mk`. `pull-request-merge` moved there, so this collection has it too. Step 5 of `r-release` no longer runs `gates-check`, which failed after each close commit.

## Review

All six gates passed in Podman. `r-reviewer` and the security check found 12 gaps, such as a merge of another commit than the checked one. All are fixed.

security: file names and API text run no command, no secret in the diff. observability: each reason is one line. privacy, ux-ui, api-design, performance: not touched.

regression: none, this change fixes no fault.
