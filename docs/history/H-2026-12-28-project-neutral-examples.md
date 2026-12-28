---
id: H-2026-12-28-project-neutral-examples
title: Remove the last traces of single projects
adrs: []
skills: [r-develop, r-review, r-record, r-node, r-python]
roadmap: []
proposals: []
---

# Remove the last traces of single projects

## Plan

`r-plan` was not invoked, because the owner asked for a check and gave the rule: the collection stays project-agnostic.

## Develop

No file named a project. One skill rule and five kinds of examples came from single projects. `r-adoption-report` read a port variable that only one project has. It now reads `HOST_PORT` and follows a value that is another variable. The examples in `container.mk`, `tooling.md`, `jacoco_repo_paths.py`, and three test files now use neutral names and ports. `make coverage` lists no changed line, because only a docstring, comments, documents, and test values changed.

## Review

All six gates passed in Podman. A comparison with the variables, file names, and ports of the ten projects finds no trace that belongs to one project only.

security, privacy, ux-ui, api-design, observability, performance: not touched, because no program behaviour changed.

Left alone: general settings that only one project uses today, and `rbe/system-prompt`, which this collection uses and which does not use this collection.

regression: none, this change fixes no fault.
