---
id: H-2026-12-29-hold-weaker-gates
title: Hold a change that weakens a gate, and refuse more ways to skip the git hooks
adrs: [R-2026-12-28-26e, R-124, R-127]
skills: [r-develop, r-shell, r-python, r-review]
roadmap: []
proposals: []
---

# Hold a change that weakens a gate, and refuse more ways to skip the git hooks

## Plan

`r-plan` was not invoked, because the owner asked for the fix of two named faults in two scripts.

## Develop

`make merge-check` let a change pass that emptied the ESLint rules, set `LINT_CMD = true`, or added a folder to `.prettierignore`. It now waits when a change touches a file that says what a gate checks, alters the command of a gate in a makefile, or removes an entry from a list of tests. A longer list of tests passes.

The guard hook `block-hook-bypass.sh` missed 9 of 12 ways to skip the git hooks, such as `env A=1 git push --no-verify`. It now reads the command as a shell does. So it also finds the option in `sh -c`, in `eval`, in quotes, or in its short form, and it refuses a changed `core.hooksPath`. It also refuses `git commit -n`. A commit message or a search that names the option passes.

shell: POSIX `sh` and `awk`. python: the tests.

## Review

security: no secret in the diff and no listener added, and neither script runs a part of its input. privacy, ux-ui-design, api-design, and observability: do not apply, because the change has no data, screen, or route, and adds no log. performance: a command of 100 KB takes at most 1.4 seconds.

An independent review found 13 faults in the first version, such as a here-string that hid the next command. All are fixed and have tests. The hook tests passed with mawk, gawk, BusyBox, and the awk of macOS.

Gates: all six passed.

Left alone: a bypass in a variable, an alias, or a script file, and `git merge --no-verify`.

regression: test_another_way_to_write_the_bypass_is_refused failed on the old code.
