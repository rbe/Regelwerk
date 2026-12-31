---
id: H-2026-12-31-gradle-dist-jar
title: The Gradle template takes the JAR of the current version
adrs: [R-2026-12-31-49a]
skills: [r-plan, r-develop, r-review, r-jvm, r-shell, r-python, r-security, r-privacy, r-ux-ui-design, r-api-design, r-observability, r-performance]
roadmap: []
proposals: []
---

# The Gradle template takes the JAR of the current version

## Plan

In a project made from the Gradle templates, `make build` passes after a change of the version, and the image gets the JAR of the current version. Out of scope: `rbe/erechnung` and `rbe/odisee26`, which have this fix already, and the release of this collection.

The owner approved this fix on 31 December 2026.

Cause: `build/libs` keeps the JAR of each earlier version. The recipe of the Gradle JAR block counted the JARs there and stopped, without a message, when it did not find exactly one.

- size: normal, because the change touches 6 files outside `docs/`.
- boundary: Gradle knows the version, so a Gradle task puts the JAR into `build/dist`. The recipe only calls the task, and the image reads only `build/dist`.
- security: no listener, no secret, no input.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: the variable `JAR_GLOB` of the template goes. `git grep` found no other use in this collection, and neither `rbe/erechnung` nor `rbe/odisee26` sets it now. The JAR in `build/dist` has the name of the Gradle project and not `NAME`. The template `Containerfile.gradle` copies `dist/*.jar`, so it takes both.
- observability: the step that failed without a message goes. A build file without the task fails with the message of Gradle that names `distJar`.
- performance: one copy of the JAR, as before.

## Develop

`r-jvm`, `r-shell`, `r-python`. The template `build.gradle` has the new task `distJar`. The Gradle JAR block of `Makefile.image` runs `$(GRADLE) assemble distJar`, and the search in `build/libs` and the variable `JAR_GLOB` are gone. `references/tooling.md` and `references/upgrade.md` of `r-jvm` say how an existing project takes the task.
The task is a `Sync`, so an old JAR in `build/dist` goes too. The two projects use `Copy`.
Decided: nothing without the owner.
Declined: `make clean` before each build, because it also removes the outputs that the next build can use again. Declined: a task in the init script `reports.gradle`, because the project names the task that packs its JAR.
Missed check: no test built a second version in one folder.
`r-review` runs the gates.

## Review

All six gates passed on Linux in host mode, without Podman. `test`: Skipped tests: 0. `integration`: Skipped tests: unknown, because this collection has no integration entry and the command is `true`.
- security: no secret in the diff, no listener, no input.
- privacy: no personal data. The test uses invented file names.
- ux-ui-design: no screen.
- api-design: finding, fixed: `upgrade.md` did not say that the JAR in `build/dist` now has the name of the Gradle project.
- observability: the step that failed without a message is gone.
- performance: finding, fixed: the Plan claimed a speed without a measurement.
- method rule, names, pattern: kept. The recipe calls the task, and Gradle chooses the JAR.
- Finding, fixed: `tooling.md` did not say that a module writes into `build/dist` of the repository root, that `Sync` removes the files of other steps, and how a Kotlin build file writes the task.
- Finding, fixed: `references/makefile.md` of `r-github-pipeline` named only the old command.
- Finding, fixed: the test of the template did not check the name of the JAR.
- Left alone: no test runs a real Gradle, because the test image of this collection has none. The runs below did it by hand.
- plan: proven: `make build` passes after a change of the version, by `test_make_build_passes_when_build_libs_keeps_the_jar_of_an_old_version` and by a run with a real Gradle: a build as 0.1.0, then as 0.2.0, then as 0.1.0 again, with both JARs in `build/libs`. The old recipe stopped with Error 1 in the same folder.
- plan: proven: the image gets the JAR of the current version. In the same run, `cmp` found the one JAR in `build/dist` equal to the JAR of the current version, and an old file in `build/dist` was gone.
- plan: proven: a build file without the task fails with `Task 'distJar' not found`, by a run with a real Gradle.
regression: `test_make_build_passes_when_build_libs_keeps_the_jar_of_an_old_version` failed on the old code.
Not run: an image build with Podman, because this machine has no Podman.
