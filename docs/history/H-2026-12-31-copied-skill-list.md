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

`make gates` passed after the last edit, with 0 skipped tests. `make agent-test` did not run, because only the owner starts it. The check also ran on the entry files of the ten projects and found nothing, and it found the list in an old entry file of one project.

An independent reviewer read the first commit and returned five findings. All five are handled:

- The merge order was missing in the plan. It stands there now, and the ten pull requests are merged.
- No test covered the line number after a paragraph of several lines. A test does now.
- The help text of the target did not name the new failure. It does now.
- The row did not say that a name counts only in backticks and that a bullet list is one paragraph. It does now.
- The row of `check-docs` had no pointer to the new check. It has one now.

- security, privacy, ux-ui-design, api-design, performance: do not apply, because the change adds no listener, secret, personal data, screen, route, or large read.
- observability: passed. The message names the file, the line, and what to do.
- plan: proven: a list of the stages or the skills fails, by `test_an_entry_file_that_lists_the_stages_or_the_skills_fails`.
- plan: proven: one to three skills in a paragraph pass, by `test_an_entry_file_that_names_a_few_skills_passes`.
- plan: proven: the message names the first line of the list, by `test_the_message_names_the_first_line_of_the_list`.
- plan: proven: the check applies only to a project, by the code of `problems()`.

regression: none, this change fixes no fault.
