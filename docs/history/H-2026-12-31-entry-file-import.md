---
id: H-2026-12-31-entry-file-import
title: Shared text of the entry file moves into the imported rules
adrs: [R-18, R-52, R-60, R-76, R-111, R-112]
skills: [r-plan, r-develop, r-python, r-shell]
roadmap: []
proposals: []
---

# Shared text of the entry file moves into the imported rules

## Plan

The text that each project copies from the entry file template moves into `rules.md`, which each project imports already, so an update of the skills carries every later change. Out of scope: a release, the entry files of the projects, and a second imported file.

- The finding: all ten projects import the same `rules.md`. Each still holds 116 to 160 words of its own copy: the entry file line, the order of the stages with the skill lists, and the text before the import. Three copies lack the rule on a project skill for a stage.
- The owner chose on 31 December 2026: "Yes, in the next release". After the release, each project gets one pull request that deletes its copy.
- size: normal, because it changes more than 3 files and adds a check, and it has no choice that is expensive to reverse.
- boundary: `rules.md` alone owns the text that is the same in each project. `CLAUDE.md` holds the facts of one project and the import line. `docs/skill-index.toon`, which `make toon` writes, is the list of the language and check skills. `check-docs` only reads.
- `check-docs` fails in a project when `CLAUDE.md` is missing or does not have the import line once.
- A check that fails on a copied text waits as [R-2026-12-31-ycc](../requirements/project-setup.md#r-2026-12-31-ycc). The update would bring it while each project still has its copy, so each update would stop.
- An entry file that still has the old text keeps working: the sentence on the start in `rules.md` replaces the old one.
- security: no listener, no secret, no command. privacy: no personal data. ux-ui-design, api-design: no screen, no route. observability: the check prints the file, the line it needs, and the count. performance: one more small file read.
- Declined: a second imported file, because `rules.md` has the same readers and the same owner.
- Declined: a list of skill names in `rules.md`, because the projects do not install the same skills, and each skill has its own description.

## Develop

`rules.md` has a part "Skills" with the order of the stages, the place of the skill list, and what a project skill is. The template, the entry file of this collection, setup mode, report mode, README, the collection map, and the rows follow. `check-docs` checks the import line. python: `check_docs.py` and the tests. shell: the comment and the help text in `check-docs.mk`. The new check passes on the entry files of all ten projects as they are now, so it does not stop their update. `r-review` runs the gates.

- Decided: the word limit of `rules.md` rises from 870 to 1000, because the template loses about as many words as `rules.md` gains. If wrong: each session reads about 115 words that could be shorter.
- Decided: a project skill is known by its name without `r-`, because a list in the entry file becomes old. If wrong: a project that names its own skill with `r-` hides it.

## Review

`make gates` passed: editorconfig, format, lint, test with no skipped test, integration, which has no entry here, and coverage. `r-reviewer` read the change and found seven points. Six are fixed. The most important: "a skill without `r-`" also meant skills of the agent tool, so the rule now names `.claude/skills/`. The seventh was declined, because `make history-close` stops on a planned row in `adrs`. A second read confirmed the fixes and found two small wording faults, which are fixed too.

- security, privacy, ux-ui-design, api-design, observability, performance: do not apply. The change moves rule text and reads one more file of the repository. It adds no listener, secret, input, personal data, screen, route, or stored data. No check agent ran for this reason.
- plan: proven: the shared text stands in `rules.md` and in no entry file, by `test_the_rules_file_and_no_entry_file_names_the_stages` and `test_only_the_rules_file_states_the_stage_addendum`.
- plan: proven: `check-docs` fails without the import line or without the entry file, by `test_a_project_whose_entry_file_does_not_import_the_rules_once_fails` and `test_a_project_without_an_entry_file_fails`.
- plan: proven: the new check does not stop the update of a project, by a run of `check_docs.py` in all ten projects.
- plan: proven: `rules.md` replaces the old sentence on the start in an entry file, in the text of `skills/r-project-setup/rules.md`.
- plan: proven: the check for a copied text waits, in the text of `docs/requirements/project-setup.md`.

regression: none, this change fixes no fault.

Not run: `make agent-test`, because only the owner starts it. So no real agent has shown yet that it works with the shorter entry file. Left alone: the entry files of the projects, which follow after the release.
