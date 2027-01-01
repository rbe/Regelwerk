---
id: H-2027-01-01-swift-app
title: A Swift skill and the build of an Apple app on a Mac
adrs: [R-2027-01-01-44t, R-2027-01-01-b6e, R-2026-12-22-63v, R-36, R-60, R-155, R-183]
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

Declined: to allow each host target in CI, because then a job could run a tool such as the Keychain. Only `app-build` in `apple-app.yml` is allowed.

## Develop

Not invoked yet.

## Review

Not invoked yet.
