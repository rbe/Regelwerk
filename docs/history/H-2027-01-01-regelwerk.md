---
id: H-2027-01-01-regelwerk
title: The collection is named Regelwerk
adrs: [R-2027-01-01-zbm, R-16, R-173, R-175, R-180, R-193, R-199, R-2026-12-14-2n9, R-2026-12-13-3u4]
skills: [r-plan, r-develop, r-review, r-shell, r-python]
roadmap: []
proposals: []
---

# The collection is named Regelwerk

## Plan

The collection has the name Regelwerk and the repository `rbe/Regelwerk` in each file, and its update targets accept the old and the new name of the repository and of the update branch. CI of a renamed repository no longer loads the tool image of its old name. Out of scope: the `apm.yml` of each project, the release, and the text of old releases, pull requests, and commits.

- size: large, because more than 20 files change, and a wrong name stops the automatic update of every project.
- boundary: `skills.mk` owns which dependency line of `apm.yml` is the collection, `sdlc.mk` owns the names of the update branches, and the condition of `skills-merge` in the template `ci.yml` repeats those branch names, because a workflow cannot read a makefile. Pattern: write the new name, accept both.
- rule change: [R-16](../requirements/collection.md#r-16), [R-173](../requirements/collection.md#r-173), [R-175](../requirements/github-pipeline.md#r-175), [R-180](../requirements/project-setup.md#r-180), [R-2026-12-14-2n9](../requirements/github-pipeline.md#r-2026-12-14-2n9), [R-2026-12-13-3u4](../requirements/project-setup.md#r-2026-12-13-3u4): "*Rename repos* rbe/ralfskills -> rbe/Regelwerk (this project; should be done here)", 2027-01-01.

- plan review: `r-reviewer` found 4 points. The plan now has the order for a project, the name of the hook folder, tests that prove both branch prefixes, and the id and the condition of the planned row.

Questions and answers:

- What does a project on v0.52.0 do with the first release after the rename? Its makefile from v0.52.0 opens the branch `ralfskills-vX.Y.Z` and puts the new `ci.yml` on it. So the new `ci.yml` and the new `skills-merge-ci` accept the prefix `ralfskills-v`. The code of `SKILLS_UPDATE_OPEN` answers this.
- What is the name of the next update branch? `regelwerk-vX.Y.Z`. An open branch of either name stops a second pull request.
- What does `skills-bump` do with `git: rbe/ralfskills` in `apm.yml`? It moves the `ref` and leaves the name. It reads the tags from `rbe/Regelwerk`.
- In which order does a project change its `apm.yml`? It takes the new tag first. The `skills-bump` of v0.52.0 finds only the old name, so a project that names `rbe/Regelwerk` too early stops with an error. The README says the order and the repair.
- What is the name of the hook folder in a project? APM names it after the repository in `apm.yml`, so `.claude/hooks/ralfskills/` becomes `.claude/hooks/Regelwerk/` when the project changes that line.
- What happens when `apm.yml` has neither name? `skills-bump` stops and names `rbe/Regelwerk`.
- Which form has the name? `Regelwerk` in text and in the repository. `regelwerk` in the APM package name, a branch, a folder of a cache, and `REGELWERK_LOG`.
- When does the old name go? [R-2027-01-01-zbm](../requirements/project-setup.md#r-2027-01-01-zbm) is the planned row. The old name goes when no `apm.yml` names it and no pull request of an old update branch is open.

- Why did CI of a renamed project fail in `make setup`? The checksum of the tool image did not hold the image name, so the cache key stayed the same and CI loaded the image with the old name. The log of that run shows both names with one checksum. `TOOL_IMAGE_REPO` now counts in the checksum of [R-199](../requirements/project-setup.md#r-199) and in the cache key of [R-193](../requirements/github-pipeline.md#r-193), so each project with `tools/Containerfile` builds its image once more after the update.

Checks:

- security: no listener and no secret. The branch prefix decides which pull request merges by itself. Both prefixes need the same job results and the same commit, and only a person or a token with write access can push such a branch.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: not HTTP. The callers use the targets `skills-bump`, `skills-update-ci`, and `skills-merge-ci`, and their names stay.
- observability: the messages of the three targets name Regelwerk. The cause of a stop stays in the message.
- performance: no data, no loop.

## Develop

Each file has the new name: the README, the entry file, the package name in `apm.yml`, the requirements, the glossary, the skill map, the hooks, the makefiles, the CI template, and the tests. `SKILLS_REPO_URL` names `rbe/Regelwerk`, the update branch is `regelwerk-vX.Y.Z`, the log variable is `REGELWERK_LOG`, and the title of a GitHub Release is `Regelwerk vX.Y.Z`.

- `skills-bump` finds the dependency under both repository names and keeps the name that it finds.
- `skills-update-ci`, `skills-merge-ci`, and the condition of the job `skills-merge` accept both branch prefixes.
- The README has a section on the change from `rbe/ralfskills` to `rbe/Regelwerk` in a project.
- The checksum of the tool image covers the image name.
- Missed check: no test changed the name of a project and compared the checksum. `test_the_checksum_changes_with_the_project_name` does this now.
- shell: the language skill for the makefiles and the hooks. python: the language skill for the tests.
- Decided: an update branch needs a full version after the prefix, because `regelwerk-v` also starts ordinary names such as `regelwerk-validation`. If wrong: an update pull request waits for a person.
- `r-review` runs the gates.

## Review

- security: one finding, fixed. The prefix `regelwerk-v` also matched other branches, which would then merge by themselves. `SKILLS_BRANCH_RE` matches the whole name.
- privacy: no personal data in the diff.
- ux-ui-design: no screen.
- api-design: not HTTP. The names of the targets stay.
- observability: no finding. Each stop names its cause.
- performance: no data and no loop.
- `r-reviewer` found 6 points in texts and comments, and 2 more after the fixes. All are fixed.
- plan: proven: each file has the new name, `git grep -i ralfskills` finds only the places that accept or explain the old name.
- plan: proven: `skills-bump` moves the pin under both names and stops with neither, `tests/test_skills_bump.py`.
- plan: proven: the tags come from the new repository, `git ls-remote --tags https://github.com/rbe/Regelwerk`.
- plan: proven: an open update branch of either name stops a second pull request, `test_an_open_update_branch_of_the_old_or_the_new_name_counts` and the same pattern in jq.
- plan: proven: the merge job accepts both prefixes, `test_the_ci_run_of_an_update_branch_with_the_old_name_merges_too` and `tests/test_ci_template.py`.
- plan: proven: the hook folder follows the repository name, a trial install with APM 0.39.4.
- plan: proven: the checksum changes with the image name, `test_the_checksum_changes_with_the_project_name`.
- regression: test_the_checksum_changes_with_the_project_name failed on the old code.
- Gates: `make gates` passed all six: editorconfig, format, lint, test with no skipped test, integration, and coverage. This collection has no integration test.
- Left alone: the changed [R-199](../requirements/project-setup.md#r-199) and [R-193](../requirements/github-pipeline.md#r-193) have no answer of the owner, so the merge waits for the owner.
