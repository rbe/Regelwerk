---
id: H-2027-01-01-upgrade-all-trial
title: What the first real run of r-upgrade-all showed
adrs: [R-2027-01-01-ayt]
skills: [r-plan, r-develop, r-python, r-review, r-record]
roadmap: []
proposals: []
---

# What the first real run of r-upgrade-all showed

## Plan

The skills `r-upgrade-all` and `r-component-upgrade` and the Go reference get the answers that the first real run on a project had to find on its own. Out of scope: a release, and a new version of any pin of this collection.

- size: normal, because four files change and they are instructions for an agent.
- boundary: `r-upgrade-all` owns the list, the targets, and the order. `r-component-upgrade` owns the checks of one component. `upgrade.md` of `r-go` holds the facts of Go.

Points of the plan:

1. A check that cannot run on the machine has its result from CI.
2. A package with no pin and the open pull requests of an update bot are in the report.
3. The runtimes come first among the major updates, and the updates that the old runtime blocked follow.
4. An extended support for an old release is no LTS line.
5. A test may follow a new interface in a major update, and its assertions stay.
6. A program with a screen or an output is compared, old against new.
7. The Go reference names the `go` line, the final image that is a distribution, and the Go version that a module needs.

Security, privacy, design, API, observability, and performance: not touched, because only instructions for an agent change.

## Develop

Not invoked yet.

## Review

Not invoked yet.
