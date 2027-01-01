---
name: r-upgrade-all
description: Updates every component of a project to the newest LTS or stable version, skips each update that breaks a check, and writes a report into build/. Use when the owner asks to update everything or to bring a whole project to the latest versions. For one component, use r-component-upgrade.
---

The general rules in `CLAUDE.md` apply.

<purpose>
This skill brings a whole project to current versions, and the project still works after it. It owns the list of the components, the target versions, the split into pull requests, and the report. `r-component-upgrade` owns the update of one component.
</purpose>

<steps>
1. Start from the newest commit of the default branch, with a clean working tree. Run the checks of `r-component-upgrade`. If a check fails, stop and tell the owner. An update on top of a failure proves nothing.
2. List every pin of the project, with its current version and each place where it stands. Read the manifests, the lock files, the `Makefile`, each Containerfile, `tools/Containerfile`, `.nvmrc`, and the workflow files. The file `upgrade.md` in the `references` folder of each installed language skill names more places.
   List only what the project names itself. An indirect dependency moves with the lock file and gets no row.
   Start the report now, as the output says, with one row for each component.
3. Look up the target version of each component, as the mode `target` says.
4. Mark each pin that this run does not change:
   - `held`: a rule of the project names the version or forbids the step. The rule stands in `CLAUDE.md`, an ADR, a requirement row, or a comment beside the pin.
   - `collection`: the value stands only in an installed `r-` skill or in a workflow file that `make workflow-sync` copies. An update of the skill collection brings the new value. The collection itself is one row, with its pinned tag and its newest tag. In the repository of the collection, these pins are its own, and this mark does not apply.
5. Split the other updates into small and major, as `r-component-upgrade` defines a major update. If a major update exists, the newest version of the present line is a small update of the same component.
6. If there is a small update, create one branch, and ask `r-record` for one history file with the Plan section for all small updates. A point of the plan is `<component>: updated, or skipped with a reason`, so a skip does not hold the merge.
7. Do the small updates one after the other, each with the mode `caller` of `r-component-upgrade`. Follow the order that `upgrade.md` gives. Components that work only together are one update.
   After each one, write its result into the report. Then a run that stops loses no result.
   If an update failed only because it needs another update of the list, try it once more after that one.
8. If the Makefile sets `TAG_VERSION_FILE` and an update changes what the project ships, raise the version once, as `r-develop` says.
   Ask `r-record` to write the Develop section with the table of the results, because the pull request keeps it and `build/` does not.
9. Run `r-review`, then `r-release`. If CI fails because of one update, revert the commit of that update, write it as skipped, and run `r-review` again.
10. Do each major update alone, one after the other, with `r-component-upgrade`. Each one gets its own plan from `r-plan`, its own branch from the default branch, and its own pull request.
    Start only when no pull request of this run is open. If one waits for the owner, or if a question of `r-plan` has no answer, the remaining major updates stay `open` in the report, and the run ends with step 11.
11. Finish the report. In the chat, give the number of components for each result, each skipped and each open update with its reason, and the path of the report. Do not repeat the full report.
</steps>

<mode name="target">
<steps>
1. Look up each version on the day of the run. Never take a version or a support date from memory. Use the command that `upgrade.md` names, `git ls-remote --tags` for a repository, or the page of the vendor or the registry. Write the source into the report.
2. If the vendor has LTS lines, the target is the newest version of the newest LTS line that is released and supported today.
3. If not, the target is the newest stable version. A preview, a beta, and a release candidate are not stable.
4. For an image, check also that its tag exists in the registry for each platform in `PLATFORMS`.
5. If the present version is newer than the target, it stays. A step back can lose data.
6. If the vendor calls the component deprecated or moved, its successor is a major update, and the report names it.
7. If no source answers, the component stays as it is, with the result `not checked`.
</steps>
</mode>

<rules>
- Skip an update instead of changing a test, a gate, or the behaviour of the project for it. If a small update needs a change of the code, treat it as a major update.
- Add no component and remove none.
- The report says `works` only for a part that a check ran. Each updated component names the check that uses it. If no test and no check uses it, it stands under `Not proven`.
- If the line of a component gets no more security fixes, and its update is skipped, held, or open, the summary names it first.
- The report is not committed. A copy outside the repository, such as a page on claude.ai, is made only when the owner asks for it.
</rules>

<output>
Save the report as `build/reports/upgrade-YYYY-MM-DD.md`. Git does not hold it. If that file exists from an earlier run, add `-2`, `-3`, and so on. The report has these parts:

- Title `Upgrade report`, the date, the project, and the commit at the start.
- `Summary`: at most 5 sentences. One sentence gives the number of components that are not checked.
- `Results`: one table row for each component: component, version before, target, version now, result, source. The result is one of `updated`, `skipped`, `open`, `held`, `collection`, `current`, and `not checked`.
- `Skipped`: for each one, the check that failed, the line of its log that shows the cause, and the id of its roadmap row.
- `Major updates`: for each one, the pull request, or the reason why it is open.
- `Held`: for each one, the rule that holds it.
- `Not proven`: each updated component that no test and no check uses, and what the owner can try by hand.
- `Checks`: each check of the last commit with its result, and each check that did not run with the reason.
</output>
