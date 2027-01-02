<purpose>
This file gives the Swift facts that `r-component-upgrade` needs. It adds no step.
</purpose>

<rules>
- The Swift toolchain is `SWIFT_IMAGE`, by default in `swift.mk` of this skill. Every recipe except `app-build` runs in it.
- The first line of `Package.swift` names the lowest tools version. It must not be higher than the version of `SWIFT_IMAGE` and of the Xcode that builds the app.
- A dependency is in `Package.swift`, and `Package.resolved` pins it. To update the pins, run `make swift ARGS='package --scratch-path build/swift update'`.
- The macOS runner is `runs-on` of `apple-app.yml`. The label `xcode-27` is a macOS image of GitHub with Xcode 27, which has Swift 6.4, as `SWIFT_IMAGE` does. The template owns it, so a project does not change it.
- The page `swift.org/install` names the newest Swift version. Swift has no LTS line.
</rules>
