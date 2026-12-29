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

`make agent-test` runs `tests/agent/run.py` in a container that holds only the skills and the cases, read-only. `tests/agent/cases.py` holds the five cases. The unit tests put a shell script in the place of the agent. It does the right work of each case, and wrong work in 12 ways, and each check gave the expected verdict. The container path ran once with an invalid key: the agent started, and the report said `did not run`.

No real agent did a case yet, because this session has no login for one. So the cases are not measured, and the first real run can show that a prompt or a check needs a change.

## Review

checks: r-security ran in the independent read, because the target passes a login to a container. The login goes by name, and no command line shows it. The other checks do not apply: the change stores no personal data, and has no screen, no API, and no program that ships.

An independent agent read the change with the scope. It found 7 points, and all are fixed:

- A correct fix with its test in a new file failed the fix case.
- The check of the outside text passed on words such as "stage".
- The review case passed when the agent named the ADR and saw no break. The prompt now asks for a last line with the broken rules.
- A private file that a later commit removed passed.
- The gates of the test project could not pass. A unit test now proves that they do.
- The saved diff left out new files, and old results stayed.
- The container held the whole working copy. It now holds the skills and the cases.

A new agent read the fixes once. It found that the gates of the test project still failed, and two new faults: a locked Git index stopped the whole run, and a right answer without the word "tag" failed. All are fixed, each with a test.

An answer that stops at the budget now counts as not run.

regression: none. The change adds a target and no shipped behaviour.
