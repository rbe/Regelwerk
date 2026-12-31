---
id: H-2026-12-31-copied-skill-list
title: Refuse a list of skills in the entry file of a project
adrs: [R-2026-12-31-ycc]
skills: [r-plan, r-develop, r-python]
roadmap: []
proposals: []
---

# Refuse a list of skills in the entry file of a project

## Plan

`make check-docs` fails in a project when its `CLAUDE.md` lists the stages or the skills again. Out of scope: a copied rule that names no skill, which report mode of `r-project-setup` finds, and a release.

- The owner chose the import of the shared text on 31 December 2026. This check was planned as [R-2026-12-31-ycc](../requirements/project-setup.md#r-2026-12-31-ycc) until each project has deleted its copy.
- Merge order: the ten pull requests that delete the copies merge first, because this check would stop the update of a project that still has its copy.
- size: normal, because it changes more than 3 files and more than 50 lines, and it is not expensive to reverse.
- boundary: `check_docs.py` reads the entry file and writes nothing. `rules.md` alone owns the shared text.
- A paragraph that names 4 or more different skills is a list. A project fact names one to three skills and passes.
- The check applies only to a project. The entry file of this collection has its own test.
- security, privacy, ux-ui-design, api-design, performance: no listener, secret, personal data, screen, route, or large read. observability: the message names the file, the line, and what to do.
- Declined: a comparison with the text of `rules.md`, because an old copy has other words, and those are the ones to find.

## Develop

`check_docs.py` has one function for the import line and one for the lists. The makefile comment, the target table, README, and the row say the same. python: the script and its tests. Decided: nothing without the owner beyond the number 4, which the plan explains.

## Review

Not invoked yet.
