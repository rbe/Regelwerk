---
id: H-2026-12-27-simplify-shared-makefiles
title: Simplify the shared makefiles
adrs: [R-11, R-206]
skills: [r-develop, r-review, r-shell, r-python]
roadmap: []
proposals: []
---

# Simplify the shared makefiles

## Plan

The owner asked for a simplification review with Fable. It covers the changes after the review of 22 December 2026. `r-plan` was not invoked.

- Declined: take the description of an open pull request from the list call, because the split of the answer costs more text than the second call costs time.
- Declined: one list parser for `history.py` and `ids.py`, because `history.py` also reads a list without brackets.
- Declined: add single names to `HELP_COMMANDS`, because no project asks for it.
- Declined: move the workflow names out of the Prettier ignore file of `r-node`, because they protect new projects now.

## Develop

- `make help` has one marker, `# help-when: <VARIABLE>`, in place of four. The makefile that owns the variable adds it to `HELP_FLAGS`, so `help.mk` names no variable of `r-github-pipeline`.
- `PODMAN_HOST_NETWORK` of `tools.mk` holds the expression that `tools.mk` and `jvm.mk` both had.
- `make pull-request` commits the paths that `history-close` deleted without a check of each path.
- `RALFSKILLS_LOG` holds the full path of the log. A target of another project then writes its own log, and the test helper needs no special case.
- Step 14 of `r-review` no longer repeats what `close.md` of `r-record` says.

One change of behavior: a target in another directory that runs inside a logged target now writes its own log.

## Review

`make gates` runs once on this branch. No subskill check applies: the change has no input, no secret, no personal data, and no screen. Not tested: GNU Make 3.81 and macOS.
