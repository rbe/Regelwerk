# Swift tooling

## `make swift-tooling`

`swift.mk` beside this skill has the targets `swift`, `swift-tooling`, and `app-build`, and the defaults of `SWIFT_IMAGE`, `SWIFT_CACHE`, `SWIFT_OPTS`, `SWIFT_RUN_ARGS`, `SWIFT_RUN`, `SWIFT`, and `SWIFT_PATHS`. The Makefile includes it with `include .claude/skills/r-swift/swift.mk` after `project.mk` or `sdlc.mk`. To change a variable, set it before that include.

`make swift-tooling` sets up a new Swift project. It does these things in order:

1. If `Package.swift` is missing, it runs `swift package init` for a library with the name of the project.
2. If `.swift-format` is missing, it writes the default rules of `swift format`.
3. It adds `build/`, `.build/`, `.swiftpm/`, and `xcuserdata/` to `.gitignore`.
4. It runs `make format-fix`.

`Package.resolved` stays in Git. It pins each dependency.

## Folders

- The package builds in `build/swift`, and `make lint` builds in `build/swift-lint`. `make clean` removes both.
- `.build` belongs to Xcode or an editor on the Mac. The Linux container does not use it, because another compiler wrote it.
- The download cache is a container volume. Its name comes from the project directory.

## Host mode

With `TOOLS=host`, `$(SWIFT)` is `swift` from `PATH`. `make host-tools` does not install Swift.
