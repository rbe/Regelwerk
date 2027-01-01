# Requirements of r-upgrade-all

The rows that the skill `r-upgrade-all` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-2027-01-01-ayt"></a>R-2027-01-01-ayt | Update everything in a project | in force | `r-upgrade-all` updates every component of a project when the owner asks for it. The target is the newest version of the newest supported LTS line, or the newest stable version when the vendor has no LTS line. The agent looks up each target on the day of the run and never takes it from memory. All small updates go into one pull request, with one commit for each component. Each major update gets its own plan and its own pull request. An update that breaks a check is taken back and skipped, and the run goes on. A pin that a rule of the project holds stays, and so does a pin that the collection sets. The skill saves the report as `build/reports/upgrade-YYYY-MM-DD.md`, and Git does not hold it. The report names each skipped update with its reason, and each updated component that no check uses. The reason is that the owner wants current versions and a project that still works. The owner chose this on 1 January 2027. This applies to a product repository and to this collection. `r-upgrade-all` owns the run and the report, and [R-104](component-upgrade.md#r-104) holds for each component. |
