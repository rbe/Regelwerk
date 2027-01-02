---
id: H-2027-01-02-branch-protection
title: Protect the default branch with make branch-protection
adrs: [R-2027-01-02-r38]
skills: [r-plan, r-develop, r-review, r-shell, r-python, r-security, r-observability]
roadmap: []
proposals: []
---

# Protect the default branch with make branch-protection

## Plan

A Make target sets one GitHub ruleset on the default branch of each named repository, so that only the named members push and merge. Out of scope: the rename of `master` branches, required CI checks, a separate GitHub account for the agent, and the run against the real repositories, which the owner does.

- The owner asked on 2 January 2027: only certain members may merge and push to main, pull requests need an approval of certain members, for all current and future repositories, if desired, with `gh` in the Makefile or a script.
- Question: how does an agent that uses the account of the owner merge? The owner chose on 2 January 2027 "Claude merges as today". So no rule in force changes. Declined: a separate GitHub account for the agent, because every pull request and every automatic update would then wait for the owner.
- security: no listener. The token comes from the environment and is in no file and no argument. The target writes only with `APPLY=1`. Repository names and logins come from the command line of the owner.
- privacy: GitHub logins and ids only, in a file under `build/`.
- ux-ui-design: no screen.
- api-design: one target and three variables. No HTTP route.
- observability: the target prints the present and the planned state for each repository, and each failure with the message of GitHub.
- performance: three to five calls for each repository.
- size: normal, because it adds a check of who may do something.
- boundary: `protect.mk` owns the ruleset and calls GitHub only through `GH` of `gh.mk`. It stores no state, GitHub holds it.

## Develop

`skills/r-github-pipeline/protect.mk` has the target, and `gh.mk` includes it. `tests/test_branch_protection.py` runs it against a fake GitHub CLI. `README.md`, the makefile reference, and step 11 of `r-onboard` name it. Used r-shell for the recipe and r-python for the test.

- Decided: the ruleset gives the owner the bypass mode `always`, because the owner asked to keep push and merge. If wrong: a direct push with the account of the owner is still possible.
- Decided: CI checks are not part of the ruleset, because the owner did not ask for them and the members would bypass them. If wrong: a member can merge a red pull request by hand, as today.
- `r-review` runs the gates.

## Review

`r-reviewer` read the branch twice, and `r-security-check` read it once. Each finding below is fixed.

- security: no secret in the diff, and the token reaches the container by its name only. Fixed: blank members would have locked everybody out, and a quote or a `*` in a variable reached the shell.
- privacy: GitHub logins and ids in `build/` only.
- ux-ui-design: no screen.
- api-design: one target and three variables with the prefix `PROTECT_`. No HTTP route.
- observability: each repository shows its present and its planned state, and each failure has a message.
- performance: three to five calls for each repository.
- Fixed from `r-reviewer`: the help group of the target, `protect.mk` in `MERGE_HOLD_FILES`, the text on approvals and on `SKILLS_TOKEN`, organizations, a name without an owner, and missing tests. The last fix refuses an organization in `PROTECT_MEMBERS`; this session checked it itself.
- Gates: editorconfig, format, lint, test, integration, and coverage passed. No test was skipped. The coverage report has no line, because it measures Python and the code is a makefile.
- Not run: a write to GitHub. The cloud session may not change settings of a repository. The dry run read two real repositories, with the id of the login given by a stand-in. GNU Make 3.81 was not run.
- Left alone: `APPLY` also counts when it comes from the environment, like `DRY_RUN`.
- plan: proven: only named members push and merge, `test_apply_lets_only_the_owner_push_and_asks_others_for_an_approval`.
- plan: proven: several repositories in one run, and one that fails does not stop the others, `test_a_failed_repository_fails_after_every_repository_was_tried`.
- plan: proven: nothing is written without `APPLY=1`, `test_without_apply_it_shows_the_plan_and_writes_nothing`.
- plan: proven: the ruleset follows the default branch and a second run updates it, `test_a_second_apply_updates_the_same_ruleset`.
- plan: proven: future repositories, step 11 of `skills/r-onboard/SKILL.md` and `README.md` name the target.
- regression: none, this change fixes no fault.
