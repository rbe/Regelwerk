---
id: H-2026-12-31-automatic-version-tags
title: CI sets the version tag of a project
adrs: [R-2026-12-31-2yj, R-57, R-168, R-120, R-182, R-196]
skills: [r-plan, r-record, r-develop, r-shell, r-python, r-review, r-security, r-observability]
roadmap: []
proposals: []
---

# CI sets the version tag of a project

## Plan

If a project names its version file, CI tags the merge commit on the default branch with the version of that file after the jobs passed. Out of scope: the pull requests in the projects, a release of this collection, a GitHub Release for a project, and a tag for a project that names no version file.

- size: normal, because the change touches a workflow and more than 3 files, and it adds one target.
- boundary: The version file of the project owns the version. `make release-tag` reads it and creates the tag. The job `release-tag` calls the target, and no other job creates a `v*` tag.
- Question: may CI set the tags in place of the owner? Answer of the owner, 31 December 2026: yes, build it.
- Question: how is a project pinned whose CI does not run? Answer of the owner: by tag, as all others. The owner sets that tag as long as the CI does not run.
- Point: a new target `release-tag` serves the projects and this collection, and the root Makefile keeps no second copy.
- Point: the job `release-tag` runs only on a push to the default branch, only when no job failed, and only when the project sets `TAG_VERSION_FILE`.
- Point: on the machine of the owner, the same target tags only the tip of the default branch. So the owner types `git pull` and `make release-tag`.
- Point: the message of `check-tag` names the command that corrects an old `origin/HEAD`.
- Point: the rules of `r-develop`, `r-release`, and `r-review` say who raises the version, who tags, and who waits for the tag before a pin moves.
- Edge cases: the tag exists or the version is not higher: nothing is tagged and the target passes. No strict version in the file: the target fails. The push of the tag fails: the target removes the local tag and fails, so a second run can try again.
- A tag starts no workflow and publishes nothing.
- security: the job holds `contents: write` and no secret. It runs only on the default branch. The version is checked as three numbers before it becomes a tag name.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: not HTTP. The public names are the variable `TAG_VERSION_FILE`, the target `release-tag`, and the output `release-tag` of `make ci-scope`.
- observability: each end of the target prints one line with the reason, and a failure says what to do.
- performance: no data is read in bulk. The job starts only in a project that sets the variable.

## Develop

`tag.mk` of `r-github-pipeline` holds `release-tag` for the projects and for this collection. The job `release-tag` of the template calls it. The skills `r-develop`, `r-release`, and `r-review` and the rows [R-57](../requirements/release.md#r-57), [R-120](../requirements/github-pipeline.md#r-120), [R-168](../requirements/review.md#r-168), [R-182](../requirements/collection.md#r-182), and [R-196](../requirements/github-pipeline.md#r-196) say who raises the version, who tags, and who waits. shell: the language skill for the recipes. python: the language skill for the tests. `r-review` runs the gates.

- Decided: the tag text is `Release vX.Y.Z`, also for this collection, because one target serves all. If wrong: the text of a new tag differs from the old tags.
- Decided: `publish-container` does not wait for `release-tag`, because a manual publish must not depend on it. If wrong: with `AUTO_PUBLISH`, the image of the run that creates the tag carries the previous version.
- Decided: if two pull requests raise to the same version, `r-release` raises it again before the second merge. If wrong: the second change has no tag until the next version.

## Review

- Gates: `editorconfig`, `format`, `lint`, `test`, `integration`, and `coverage` passed in Podman. No test was skipped. `integration` is empty in this collection.
- security: the job holds `contents: write` only, the checkout is pinned by commit, and the version is checked with `SEMVER_RE`.
- privacy: does not apply, no personal data.
- ux-ui-design: does not apply, no screen.
- api-design: the variable, the target, and the output of `ci-scope` are in `references/makefile.md`.
- observability: each end of the target prints its reason.
- performance: does not apply, no bulk data.
- An independent review found 8 points, and a second one found 2. All are fixed: in this collection a person could tag an unmerged commit, a rule asked for a version in each change of this collection, two pull requests could take one version, four texts still named only the owner, one test and one report row were missing, a tag that exists only on one machine counted as done, a leading zero passed, and a remote that does not answer got a false message.
- plan: proven: one target serves the projects and this collection, `ReleaseTag` and `ProjectTag` in `tests/test_release_tag.py`.
- plan: proven: the job runs only after a passed push to the default branch of a project with `TAG_VERSION_FILE`, `test_the_tag_job_runs_only_after_a_passed_push_to_the_default_branch` and `test_a_project_without_a_version_file_starts_no_tag_job`.
- plan: proven: a person tags only the tip, `test_the_owner_cannot_tag_a_commit_that_is_not_merged` and `test_a_person_cannot_tag_a_branch_of_this_collection`.
- plan: proven: `check-tag` names the command for an old `origin/HEAD`, `test_the_owner_cannot_tag_a_commit_that_is_not_merged`.
- plan: proven: the skills say who raises, tags, and waits, the files `r-develop/SKILL.md`, `r-release/SKILL.md`, and `r-review/references/merge-order.md`.
- regression: none, this change fixes no fault.
- Left alone: the job has not run on GitHub in a project yet. Its first run comes with the first project that sets `TAG_VERSION_FILE`.
