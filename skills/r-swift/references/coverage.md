# Coverage, changed tests, format, and lint in a Swift project

## `make coverage`

- `make coverage` runs the tests once for each folder `Tests/<name>Tests/`. The folder has the name of its test target. A test file in another folder of `Tests/` fails the target.
- `swift_cover_map.py` from `r-project-report` reads the reports that LLVM exports. It writes the Cobertura file that diff-cover reads, and the coverage map: each test target, and the Swift files that its tests ran.
- The report covers the package only. A file of the app target is not in it, so `make merge-check` waits for the owner when a change adds such a file.

## `make test-changed`

- `make test-changed` selects by test target, and gives each name to `swift test --filter`.

## `make format`

- `swift format lint --strict` names each place that the formatter would change, and each broken rule of `.swift-format`. `make format-fix` repairs most of them.

## `make lint`

- The compiler builds the package and its tests with `-warnings-as-errors`. It does not apply this to a dependency.
