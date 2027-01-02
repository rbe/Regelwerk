---
id: H-2027-01-01-swift-app
title: A Swift skill and the build of an Apple app on a Mac
adrs: [R-2027-01-01-44t, R-2027-01-01-b6e, R-2026-12-22-63v, R-36, R-60, R-155, R-183, R-99, R-186, R-2026-12-22-8qx, R-200, R-75]
skills: [r-plan, r-develop, r-review, r-record, r-python, r-shell]
roadmap: []
proposals: []
---

# A Swift skill and the build of an Apple app on a Mac

## Plan

A project can be written in Swift, with each gate in a Linux container, and its app for Mac and iPhone builds with Xcode on a macOS runner. Out of scope: the app itself, its repository, signing, TestFlight, the App Store, and a target that installs the app on a device.

- size: large, because the change touches more than 20 files and adds a language.
- boundary: `swift.mk` of `r-swift` owns the Swift targets, `r-project-report` owns the coverage map, and `apple-app.yml` only calls `make app-build`. The pattern is that of `r-go`: one include file, one Makefile template, one cover map script.

Questions and answers:

- Where does the app live? The owner chose "Yes, in its own repository" on 1 January 2027, and with it this first step in Regelwerk. The option said that the owner sees the rule text before the merge. So this pull request waits for the owner.
- Who uses the app? The owner chose "Only me" on 1 January 2027. So CI signs nothing, and the owner installs the app from Xcode.
- Why a macOS job? An agent in a cloud session has no Mac, so no other check says that the app compiles.
- security: no listener and no secret. The new job can only read the repository.
- observability: each new target names the missing setting or tool when it fails.
- privacy, ux-ui-design, api-design, and performance: no personal data, no screen, no HTTP route, and no slow path.

- rule change: [R-75](../requirements/project-setup.md#r-75), [R-36](../requirements/collection.md#r-36), [R-2026-12-22-63v](../requirements/project-setup.md#r-2026-12-22-63v): "Podman w/ Linux containers is an often fitting standard, not a hard rule. So we can run Apple in Apple, on a host, in a virtualized macOS, or a container - local and on GitHub.", 2027-01-02.
- plan review: `r-reviewer` read the plan together with the first commit. It named 10 points. All are fixed, except that the owner still has to answer about the changed rules: the template in [R-183](../requirements/github-pipeline.md#r-183), `ci.yml` only in [R-99](../requirements/github-pipeline.md#r-99), and Swift files in [R-2026-12-22-8qx](../requirements/project-setup.md#r-2026-12-22-8qx).

Declined: to allow each host target in CI, because then a job could run a tool such as the Keychain. Only `app-build` in `apple-app.yml` is allowed.

## Develop

The skill `r-swift` has `swift.mk`, `app.mk`, a Makefile template, the workflow template `apple-app.yml`, and four reference files. `swift_cover_map.py` reads the coverage that LLVM exports. `host-targets.sh` allows `app-build` in `apple-app.yml` and no other pair. `workflow-sync` updates `apple-app.yml`. `merge-check.sh` and `skipped-tests.sh` know the tests of Swift. `ci-status` and `ci-log` read the run of `ci.yml` only, because a commit can now have two runs.

python and shell: the language skills for the scripts and the makefiles.

- Decided: the linter is the compiler with each warning as an error, because `swift format` already is the format gate. If wrong: a project adds a linter later.
- Decided: the runner is `xcode-27`, because Xcode 27 has Swift 6.4, the version of the Linux image. If wrong: one line of the template changes.
- Decided: a file of the app that no coverage report names lets a merge wait for the owner. If wrong: the owner is asked more often than needed.

## Review

- security: no secret in the diff, no new listener, and the new job can only read. One low finding, a path that was not resolved, is fixed.
- privacy: does not apply, no personal data.
- ux-ui-design: does not apply, no screen.
- api-design: does not apply, no HTTP route and no library interface.
- observability: each failure of `app-build`, `swift`, and the coverage map names its cause.
- performance: does not apply, the map reads one small report for each test target.

An independent review named 10 points and a second one 3 points. All are fixed, except the open answer of the owner. Left alone: an indented `func testX` with `@Test` above it counts as two tests in `merge-check`, in the added and in the removed lines.

Gates: the pull request names the result of `make gates`, because the run comes after the last edit of this file.

- plan: proven: each gate of a Swift project runs in a Linux container, `make format`, `lint`, `coverage`, and `test-changed` passed on a sample project in the image `swift:6.4.4-bookworm`. `make test` stopped there at the id check, because the sample has no board, and `swift test` passed in the coverage run.
- plan: not proven: the app builds with Xcode on a macOS runner. The tests use a fake `xcodebuild`. The first push of the app repository can prove it.
- plan: proven: only `app-build` in `apple-app.yml` runs in CI, `test_only_app_build_in_apple_app_yml_runs_in_ci` passes.
- plan: proven: the workflow reads only and the build signs nothing, the tests in `tests/test_apple_app.py` pass.
- regression: none, this change fixes no fault.
