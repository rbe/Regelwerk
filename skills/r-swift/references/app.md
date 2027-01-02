# An app for Mac and iPhone

## Parts

- One app target with the destinations Mac and iPhone holds the SwiftUI code. It stands in the folder of the Xcode project, such as `App/`.
- The package at the root holds the logic. The Xcode project names it as a local package.

## `make app-build`

- The target needs Xcode, so it runs on macOS: on the Mac of the owner, in a virtual macOS, or on a macOS runner of GitHub. So it is a host target: the Makefile sets `HOST_TARGETS = app-build`.
- `APP_PROJECT` is the path of the `.xcodeproj`. Without it, the project has no target `app-build`. `APP_SCHEME` is the shared scheme, by default the name of the project file. The scheme must be shared, or the runner does not find it.
- `APP_PLATFORMS` is `macOS iOS_Simulator`. An underscore stands for a space.
- The target signs nothing, so it needs no Apple account and no secret. To install the app on a device, the owner runs it from Xcode, which signs it.

## `apple-app.yml`

- Copy `templates/apple-app.yml` of this skill to `.github/workflows/apple-app.yml`. The file stays equal to its template. `make workflow-sync` of `r-github-pipeline` updates it.
- It runs `app-build` on a macOS runner, the environment of Apple. No workflow may run another host target. `make lint` checks this.
- It runs only when a file changes that the build of the app reads, because GitHub counts a macOS minute of a private repository many times over a Linux minute.
- Its job has the permission to read the repository and no secret.
- `make ci-status` and `make ci-log` read the run of `ci.yml` only. `make pull-request-merge` counts every check of the commit, so a failed build of the app also stops the merge. `make ci-log RUN=<id>` reads the log of an `apple-app.yml` run.
