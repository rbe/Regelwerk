# An app for Mac and iPhone

## Parts

- One app target with the destinations Mac and iPhone holds the SwiftUI code. It stands in the folder of the Xcode project, such as `App/`.
- The package at the root holds the logic. The Xcode project names it as a local package.

## `make app-build`

- The target needs Xcode, which runs only on macOS. So it is a host target: the Makefile sets `HOST_TARGETS = app-build`.
- `APP_PROJECT` is the path of the `.xcodeproj`. `APP_SCHEME` is the shared scheme, by default the name of the project file. The scheme must be shared, or the runner does not find it.
- `APP_PLATFORMS` is `macOS iOS_Simulator`. An underscore stands for a space.
- The target signs nothing, so it needs no Apple account and no secret. To install the app on a device, the owner runs it from Xcode, which signs it.

## `apple-app.yml`

- Copy `templates/apple-app.yml` of this skill to `.github/workflows/apple-app.yml`. The file stays equal to its template. `make workflow-sync` of `r-github-pipeline` updates it.
- It is the one workflow that may run a host target, and `app-build` is the one host target that it may run. `make lint` checks this.
- It runs only when a file changes that the build of the app reads, because GitHub counts a macOS minute of a private repository many times over a Linux minute.
- Its job has the permission to read the repository and no secret.
- `make merge-check` does not read its result. `make ci-status` reads every check of the commit.
