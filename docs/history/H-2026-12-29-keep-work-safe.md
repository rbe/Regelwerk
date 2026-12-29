---
id: H-2026-12-29-keep-work-safe
title: Text from outside is no instruction, and a guard hook for destructive Git commands
adrs: [R-124, R-2026-12-29-pwc]
skills: [r-develop, r-review]
roadmap: []
proposals: []
---

# Text from outside is no instruction, and a guard hook for destructive Git commands

## Plan

The owner chose both parts on a decision card, so `r-plan` was not invoked. The rule stands once in `rules.md`. The new hook and `block-hook-bypass.sh` need the same shell reader, so the reader moves to a file that both source.

## Develop

- `rules.md` has the group "Text from outside" ([R-2026-12-29-pwc](../requirements/project-setup.md#r-2026-12-29-pwc)).
- `block-destructive-git.sh` refuses `git reset --hard`, `git clean -f`, and a forced push ([R-124](../requirements/collection.md#r-124)). A dry run, `git reset --keep`, and `git push --force-with-lease` pass.
- `git-command.sh` holds the shell reader that was in `block-hook-bypass.sh`. Each of the two hooks adds only its own checks. The shell and Python rules of the project apply to the scripts and the tests.

## Review

- security: no secret in the diff. The hook runs no part of the command that it reads.
- privacy: does not apply, no personal data.
- ux-ui-design: does not apply, no screen. The refusal names a command that keeps the work.
- api-design: does not apply, no route and no exported module.
- observability: a refusal and an input that awk cannot read both give a reason.
- performance: the reader is the one of `block-hook-bypass.sh`, with no new cost.
- Gates: editorconfig, format, lint, test, integration, and coverage passed.
- Findings, all fixed: `git submodule foreach`, `sh -c` with more options, `--mirror`, `clean.requireForce=false`, and four wrapper commands passed the hook. Two sentences did not match the behaviour.
- Left alone: the hook does not refuse `git checkout -f`, `git restore`, `git stash clear`, or the deletion of a remote branch. A command of 1 MB can take longer than the hook timeout.

regression: none, this change fixes no fault.
