---
id: H-2027-01-02-permissions-image
title: agent-permissions runs without the tool image of the project
adrs: []
skills: [r-python]
roadmap: []
proposals: []
---

# agent-permissions runs without the tool image of the project

## Plan

`make agent-permissions` uses the plain Python image, so the update job of the skills passes in a project whose `PYTHON_IMAGE` is its tool image. Out of scope: every other target that uses `PYTHON`.

- The owner asked on 2 January 2027: "Release now." After v0.55.0, the update job of one project failed at this target, because its tool image did not exist in the job. I read this in the log of the job.
- size: small, because one variable of one target changes.
- rules: [R-2027-01-02-zuj](../requirements/project-setup.md#r-2027-01-02-zuj).

## Develop

`PYTHON_PLAIN_IMAGE` of `podman-python.mk` holds the plain image, and `agent-permissions` of `skills.mk` sets `PYTHON_IMAGE` to it. The row says why. The new test fails without the change.

- Decided: the target uses the plain image and does not build the tool image, because the script needs only the standard library. If wrong: a project on another Python version runs this one script with 3.13.

## Review

Not invoked yet.
