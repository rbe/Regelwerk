---
id: H-2026-12-29-refuse-hidden-characters
title: Refuse hidden characters in the files of the collection
adrs: [R-2026-12-29-jex]
skills: [r-develop, r-review, r-record, r-python]
roadmap: []
proposals: []
---

# Refuse hidden characters in the files of the collection

## Plan

`r-plan` was not invoked, because the owner asked on 29 December 2026 to build idea 3 of a report. The scope of this slice is its first part: `make test` refuses hidden Unicode characters in skills, agents, and hooks. The second part, the pins of the GitHub Actions, is a slice of its own. Out of scope: the files of the projects.

## Develop

The test reads each file outside the folders that tools write, such as `build/`, and not only the skills, because a makefile and a requirement row reach an agent too. The files of the collection held no hidden character, so no file changed.

## Review

checks: none apply. The change adds a test and no shipped behaviour.

An independent agent read the change and found four points. The test did not run in a container with a Git worktree, eight invisible characters were missing from the list, file names were not read, and the row did not say that the test refuses more than hidden characters. All are fixed. A new agent read the fixes once and found that a committed file in a folder named `build` escaped the test, and that a broken file name passed. Both are fixed.

regression: none. No shipped file changes.
