---
id: H-2026-12-27-help-topics
title: make shows an overview on one screen, and make help TOPIC= lists a topic
adrs: [R-11]
skills: [r-develop, r-record, r-shell, r-python, r-review]
roadmap: []
proposals: []
---

# make shows an overview on one screen, and make help TOPIC= lists a topic

## Plan

`r-plan` was not invoked, because the request named the fault and the goal. The output of `make` had about 90 to 100 lines in a project. The goal is one screen with the categories and a few important commands, and `make help TOPIC=` for the commands of a category.

The five groups that exist are the topics. No target moved to another group.

## Develop

- `make` and `make help` print the important commands and the five topics, in about 22 lines.
- `make help TOPIC=<topic>` lists each command of a topic with its full text. Upper and lower case both work. `TOPIC=all` prints the old full list.
- An unknown topic fails and names the topics.
- `HELP_COMMANDS` holds the important commands. The overview skips a command that the project does not have. A project may set its own list.
- `run`, `stop`, and `install` were listed also in a project that does not switch them on. They are now hidden there.
- `HELP_NOTES` is gone. Its two lines took space in the overview, and no project sets it.
- `r-review` and `r-release` now look for `pull-request` in `make help TOPIC=delivery`.

python: the tests in `test_project_report.py`. shell: the makefiles.

## Review

`make gates` passed in Podman in a cloud session: editorconfig, format, lint, test, integration, and coverage.

The new files were copied into a working copy of four product repositories. The overview has 19 to 22 lines there, with no row over 80 characters except the lead line that a project sets itself. The largest topic, Delivery, has 26 commands. The awk that macOS uses gives the same output as the awk of Debian.

security: no listener, no secret. `TOPIC` reaches awk as the typed value of the person who runs make. privacy: no personal data. ux-ui-design: a text screen, and no state shows by colour. api-design: `HELP_COMMANDS` and `TOPIC` are new, and `HELP_NOTES` is removed. observability: an unknown topic fails with the names of the topics. performance: one awk run, as before.

Findings: the reference `makefile.md` still described the full list. It is fixed.

Left alone: a command that only one project uses often, such as `dev`, is not in the overview until that project sets `HELP_COMMANDS`.

Not run: make on macOS.
