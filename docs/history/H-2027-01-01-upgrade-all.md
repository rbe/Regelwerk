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
- rule change: R-104, R-60: "Build it, majors separately", 2027-01-01.
- size: large, because a new skill is a new part of the collection.
- boundary: `r-upgrade-all` owns the list, the target version, the order, the split into pull requests, and the report. It calls `r-component-upgrade` for each component, and that skill alone changes a pin, runs the checks, and takes a failed update back. `r-plan` plans each major update. `r-review` and `r-release` ship each pull request. The pattern is that of `r-onboard`: a skill that is the order of other skills.

Points of the plan:

1. `skills/r-upgrade-all/SKILL.md` with these steps: check that the default branch is green, list every pin, look up each target, sort, update one after the other with one commit each, ship, do the major updates, and report.
2. The target version: the newest version of the newest LTS line that is supported now. Without LTS lines, it is the newest stable version. The source is the vendor or the registry on the day of the run, and never the memory of the model.
3. A major update is a new first number, a new second number when the first is 0, a new release line of a runtime or a base image, or a breaking change that the project uses. Until it runs, the component gets the newest version of its present line.
4. A pin that a rule of the project holds back stays. A pin that this collection sets stays too, because an update of the collection replaces it. The report names both.
5. The report `build/reports/upgrade-YYYY-MM-DD.md` names each component with its result, each skipped update with its reason, and each updated component that no test and no gate uses. The agent writes each result at once, so a run that stops keeps them.
6. `r-component-upgrade` also runs `make build` before and after, because no gate builds the image. Without this, a broken base image passes. It allows the one slice of `r-upgrade-all`.
7. The requirement row, the list of skills in [R-60](../requirements/project-setup.md#r-60), the exception in `r-plan`, the README, the glossary, the dependency diagram, and a unit test follow.

Security: no listener, no secret. The skill runs the package managers that the project already uses, and it takes versions only from the vendor or the registry. Privacy: no personal data. Design: no screen. API: no route. Observability: a run that stops leaves a report with each result so far. Performance: one run of the checks for each component. This is slow, but it names the update that fails.

- Edge cases: nothing to update gives a report and no pull request. A check that fails on the unchanged default branch stops the run before the first update. A source that does not answer leaves the component as it is, with the result "not checked". Two components that need each other move as one update. A present version that is newer than the LTS stays, because a step back can lose data.

## Develop

Not invoked yet.

## Review

Not invoked yet.
