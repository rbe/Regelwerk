---
id: H-2027-01-01-upgrade-all
title: A skill updates everything in a project and reports what it skipped
adrs: [R-2027-01-01-ayt, R-104, R-60]
skills: [r-plan, r-develop, r-review, r-record, r-python]
roadmap: []
proposals: []
---

# A skill updates everything in a project and reports what it skipped

## Plan

The new skill `r-upgrade-all` updates every component of a project to the newest LTS or stable version, skips an update that breaks a check, and writes a report. Out of scope: a Make target that lists the versions, a scheduled run, an update of a real project, and a release of this collection.

The owner asked on 1 January 2027: "Do we have a skill to “update anything to latest LTS” in a project? It must be ensured that everything still works, maybe done updates need to be slipped and a report should be created". "Slipped" is read as "skipped".

- Question: build the skill, and how does it treat major versions? Answer: "Build it, majors separately". The small updates go into one pull request. Each major update gets its own plan and its own pull request.
- rule change: [R-104](../requirements/component-upgrade.md#r-104), [R-60](../requirements/project-setup.md#r-60): "Build it, majors separately", 2027-01-01.
- rule change: [R-104](../requirements/component-upgrade.md#r-104): "It must be ensured that everything still works", 2027-01-01.
- size: large, because a new skill is a new part of the collection.
- boundary: `r-upgrade-all` owns the list, the target version, the order, the split into pull requests, and the report. It calls `r-component-upgrade` for each component, and that skill alone changes a pin, runs the checks, and takes a failed update back. `r-plan` plans each major update. `r-review` and `r-release` ship each pull request. The pattern is that of `r-onboard`: a skill that is the order of other skills.

Points of the plan:

1. `skills/r-upgrade-all/SKILL.md` with these steps: check that the default branch is green, list every pin, look up each target, sort, update one after the other with one commit each, ship, do the major updates, and report.
2. The target version: the newest version of the newest LTS line that is supported now. Without LTS lines, it is the newest stable version. The source is the vendor or the registry on the day of the run, and never the memory of the model.
3. A major update is a new first number, a new second number when the first is 0, a new release line of a runtime or a base image, or a breaking change that the project uses. Until it runs, the component gets the newest version of its present line.
4. A pin that a rule of the project holds back stays. A pin that this collection sets stays too, because an update of the collection replaces it. The report names both.
5. The report `build/reports/upgrade-YYYY-MM-DD.md` names each component with its result, each skipped update with its reason, and each updated component that no test and no gate uses. The agent writes each result at once, so a run that stops keeps them.
6. `r-component-upgrade` also runs `make build`, and `make image-ci` when the build does not run it, because no gate builds the image. Without this, a broken base image passes.
7. `r-component-upgrade` has the mode `caller` for the small updates: the caller owns the branch, the history file, and the first baseline. The skill alone defines which update is major and how a failed update goes back.
8. A skipped update gets a roadmap row with `severity: low` when the defect report form allows it, so a skip does not hold the good updates.
9. The `upgrade.md` of each language names where the newest versions stand.
10. The requirement row, the list of skills in [R-60](../requirements/project-setup.md#r-60), the exception in `r-plan`, the README, the glossary, the dependency diagram, and a unit test follow.

- plan review: `r-reviewer` found 10 points. Each changed the plan: points 6 to 9 are new, and the skill says what happens when the pull request waits or its CI fails, when a major update has an open question, and that the collection is only reported. The result table also goes into the pull request, because `build/` can be lost.

Security: no listener, no secret. The skill runs the package managers that the project already uses, and it takes versions only from the vendor or the registry. Privacy: no personal data. Design: no screen. API: no route. Observability: a run that stops leaves a report with each result so far. Performance: one run of the checks for each component. This is slow, but it names the update that fails.

- Edge cases: nothing to update gives a report and no pull request. A check that fails on the unchanged default branch stops the run before the first update. A source that does not answer leaves the component as it is, with the result "not checked". Two components that need each other move as one update. A present version that is newer than the LTS stays, because a step back can lose data.

## Develop

The skill, the mode `caller`, the definition of a major update, and the longer list of checks are written. The `python` skill was used for the unit test. Each language file names where the newest versions stand.

- Decided: an update that changes a workflow file or a gate file stays in the pull request of the small updates, because the owner chose one pull request for them. If wrong: that pull request waits for the owner.
- Decided: a skipped update stays as a roadmap row, because Git does not hold the report. If wrong: the board has rows that the owner does not need.
- Decided: a new release line of a runtime, such as Python 3.13 to 3.14, is a major update, because it can remove functions. If wrong: the owner gets more pull requests.
- Tried on copies of two projects: `make go ARGS='list -m -u all'` and `make npm ARGS='outdated'` print the newest versions. The Go list marked three modules as deprecated, so the skill now treats a successor as a major update.
- Not tried: a whole run of the skill on a project. The pages for Go and Python were not reachable from this session, so their addresses are not checked. The Node page, the Gradle address, and the PyPI address answered.

`r-review` runs the gates.

## Review

- security: `r-security-check` found nothing. No secret, listener, or input is in the diff.
- privacy: not touched, no personal data in the diff.
- ux-ui-design: not touched, no screen in the diff.
- api-design: not touched, no route and no exported function in the diff.
- observability: the skill writes each result into the report at once, so a run that stops still shows what it did.
- performance: one run of the checks for each component. The skill claims no gain in speed.
- plan: proven: the skill with its steps, skills/r-upgrade-all/SKILL.md and test_upgrade_all_skips_what_breaks_and_writes_a_report.
- plan: proven: the target version from a source of the day, skills/r-upgrade-all/SKILL.md and test_upgrade_all_skips_what_breaks_and_writes_a_report.
- plan: proven: the definition of a major update, skills/r-component-upgrade/SKILL.md.
- plan: proven: held pins and pins of the collection stay, skills/r-upgrade-all/SKILL.md.
- plan: proven: the report with its results, skills/r-upgrade-all/SKILL.md and test_upgrade_all_skips_what_breaks_and_writes_a_report.
- plan: proven: the build and the image check beside the gates, skills/r-component-upgrade/SKILL.md and test_upgrade_skills_update_one_component_with_a_baseline.
- plan: proven: the mode `caller`, skills/r-component-upgrade/SKILL.md and test_upgrade_all_skips_what_breaks_and_writes_a_report.
- plan: proven: a skipped update gets a roadmap row, skills/r-upgrade-all/SKILL.md and skills/r-component-upgrade/SKILL.md.
- plan: proven: each language names where the newest versions stand, `upgrade.md` of the five language skills.
- plan: proven: requirement row, skill list, `r-plan`, README, glossary, diagram, and test, `make links-check` and `make test`.
- regression: none, this change fixes no fault.

`r-reviewer` found 10 points in the change and 4 in the fixes. All 14 are fixed. The largest were: a project without an image stopped at the first step, a failed major update blocked the later ones, and a pin that names only a line had no result. The author checked the fixes of the last 4 points.

`make gates` passed: editorconfig, format, lint, test, integration, and coverage. No test was skipped. The integration gate of this repository runs nothing. All changed lines of code are covered.

Left alone: the unit test proves the sentences of the skill and not what an agent does with them. No whole run on a project was done.
