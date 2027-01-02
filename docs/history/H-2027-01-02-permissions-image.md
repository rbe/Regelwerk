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

The session that wrote the change read the diff. It started no check agents, because the change is small.

- security: the target gets no new input. The plain image is the default image of every other Python target.
- privacy: no personal data.
- ux-ui-design: no screen.
- api-design: one new makefile variable, and no changed one.
- observability: the output of the target stays the same.
- performance: the update job builds no tool image for one script.
- plan: proven: the target runs without the tool image, `test_it_needs_no_tool_image_of_the_project`, and a run with Podman in a copy of that project, where the tool image did not exist.
- regression: none found. `make gates` passed in Podman, with the other tests of `tests/test_agent_permissions.py`.
- Not run: the update job on GitHub, and GNU Make 3.81 on macOS.
