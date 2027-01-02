# Requirements of r-component-upgrade

The rows that the skill `r-component-upgrade` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-104"></a>R-104 | Upgrade one component | in force | `r-component-upgrade` updates a component to a newer version, with the gates run before and after the change of the one pin. It also runs `make build` and the smoke check of the image, because no gate builds the image. A major update has its own slice. Small updates of one request, and those of [R-2027-01-01-ayt](upgrade-all.md#r-2027-01-01-ayt), share one slice and one pull request, with one commit for each component. The skill defines which update is major. A pin names an exact version. If a gate or one of these checks fails, each changed file returns to the old version and a roadmap row of the kind `defect` records it. This applies to a product repository that installs the skill. `r-component-upgrade` owns the procedure, and the file `references/upgrade.md` of each language skill owns where its language pins versions. |
