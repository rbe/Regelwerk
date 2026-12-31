---
id: H-2026-12-31-gradle-dist-jar
title: The Gradle template takes the JAR of the current version
adrs: [R-2026-12-31-49a]
skills: [r-plan, r-develop, r-jvm, r-shell, r-python]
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

Not invoked yet.
