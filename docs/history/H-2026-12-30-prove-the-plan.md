---
id: H-2026-12-30-prove-the-plan
title: Prove each point of the plan and list decisions
adrs: [R-2026-12-30-3td, R-2026-12-30-yp5, R-2026-12-30-cfq, R-2026-12-30-7vr, R-2026-12-30-8ke, R-113, R-2026-12-28-26e]
skills: [r-develop, r-review, r-record, r-python, r-shell]
roadmap: []
proposals: []
---

# Prove each point of the plan and list decisions

## Plan

`r-plan` was not invoked, because the owner chose six ideas from a report on 30 December 2026. The scope:

1. The review checks that each point of the plan was built and proven. If one is not, the pull request waits for the owner.
2. The pull request lists each decision that the agent took without the owner.
3. The agent reproduces a fault and finds its cause before it fixes it.
4. The plan asks about edge cases, such as limits, rounding, and running twice.
5. A new way to do an existing action keeps the rules of the old way.
6. A defect report names the check that should have caught the defect.

Out of scope: a release, and the five ideas that the report puts off.

## Develop

`make merge-check` reads the lines `plan:` of the Review section, and its tests cover a missing line, a point without proof, and a corrected text. The other five ideas are rules in the skills and in the agent `r-reviewer`. The tests check that the rules stand in the text. They do not show that an agent follows them. The tests of `r-python` and the script of `r-shell` keep their language rules.

- Decided: a history file without a line `plan:` waits for the owner, because a forgotten line would hide a missing part. If wrong: a finished pull request waits without need.
- Decided: only the newest history file of a branch counts, because a missing point can be built later on the same branch. If wrong: a line that the agent does not repeat hides a gap.
- Decided: `make merge-check` does not ask for a line `Decided:`, because `r-reviewer` reports a choice that no line names. If wrong: a forgotten line reaches the pull request unseen.
- Decided: the agent answers an edge case itself when only one answer makes sense, because more questions cost the owner time. If wrong: the answer stands in the pull request as a line `Decided:`.
- Decided: a fault that does not appear gets no fix, because nobody can prove such a fix. If wrong: a rare fault waits for the answer of the owner.
- Decided: a point that only changes text counts as proven by the file that holds it. If wrong: a pull request with weak text merges without the owner.

## Review

Not invoked yet.
