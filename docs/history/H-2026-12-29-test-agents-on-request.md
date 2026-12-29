---
id: H-2026-12-29-test-agents-on-request
title: Test on request whether an agent follows the skills
adrs: [R-2026-12-29-2g7]
skills: [r-develop, r-review, r-record, r-project-setup, r-python]
roadmap: []
proposals: []
---

# Test on request whether an agent follows the skills

## Plan

`r-plan` was not invoked, because the owner asked on 29 December 2026 to build idea 5 of a report. The scope: a Make target runs about five test tasks with a real agent, such as whether `r-plan` asks before it edits, and only when the owner asks for it. Out of scope: a run of the agent in a gate or in CI, a comparison with an agent that has no skills, and a change of a skill.

## Develop

`make agent-test` runs `tests/agent/run.py` in a container with the repository read-only. `tests/agent/cases.py` holds the five cases. The unit tests put a shell script in the place of the agent. It does the right work of each case once, and wrong work in 11 ways, and each check gave the expected verdict. The container path ran once with an invalid key: the agent started, and the report said `did not run`.

No real agent did a case yet, because this session has no login for one. So the cases are not measured, and the first real run can show that a prompt or a check needs a change.

## Review

Not invoked yet.
