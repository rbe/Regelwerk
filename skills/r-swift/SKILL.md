---
name: r-swift
description: Swift. Applies the Swift rules to a change. Use when r-swift is installed and the files in hand are Swift, also for a SwiftUI app for Mac or iPhone. The stage skill still applies.
kind: language
files: [swift]
names: [Package.swift, Package.resolved]
stages: [r-develop]
---

The general rules in `CLAUDE.md` apply.

<purpose>
This skill gives the Make targets and the code rules for Swift files. The logic of an app is a Swift package that builds and passes its tests in a Linux container. Only the app itself needs Xcode on a Mac.
</purpose>

<steps>
1. If the project is new or `Package.swift` is missing, read `references/tooling.md`, then run `make swift-tooling`.
2. Edit the Swift files by the rules below.
3. If the project has an Xcode project, read `references/app.md`, and run `make app-build` on a Mac. Without a Mac, the workflow `apple-app.yml` runs it after the push.
4. If a one-off Swift command is necessary, run `make swift ARGS='...'`.
</steps>

<rules>
- `$(SWIFT)` runs Swift in Podman on this machine. The targets `swift` and `swift-tooling` are in `swift.mk` beside this skill, which also includes `app.mk` with `app-build` when `APP_PROJECT` is set. The Makefile includes it after `project.mk`.
- The formatter is `swift format`. The linter is the compiler: `make lint` builds the package and its tests with each warning as an error.
- The package in `Sources/` holds each rule, each calculation, and each call of a service. It imports no SwiftUI, UIKit, or AppKit, because these do not exist on Linux.
- The app target holds only the views, the entry point, and the code that needs an Apple framework. A view decides nothing that a test must prove.
- Code that needs an Apple framework, such as the Keychain, stands behind a protocol of the package, so a test can replace it.
- A test file stands in `Tests/<name>Tests/`, the folder of its test target, and its name ends with `Tests.swift`. Its `// id:` lines stand at the top of the file. A new test uses Swift Testing (`@Test` and `#expect`).
- A target has one job. A `public` name has a doc comment.
- Throw an error or return it. Do not ignore one with `try?`. Use `!`, `try!`, and `fatalError` only for an error that no caller can handle.
- A type that two tasks use is `Sendable`. Do not silence the check with `@unchecked Sendable` or `nonisolated(unsafe)` without the reason in a comment.
</rules>

<references>
- `references/tooling.md`: read it before `make swift-tooling` runs, when you change `swift.mk`, or when a cache or the build folder is the question.
- `references/coverage.md`: read it when `make coverage`, `make test-changed`, `make format`, or `make lint` fails.
- `references/app.md`: read it when the project has an Xcode project, or when `make app-build` or `apple-app.yml` is the question.
- `references/upgrade.md`: read it when `r-component-upgrade` updates a component of this language.
</references>
