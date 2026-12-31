---
id: H-2026-12-31-changed-rules
title: Show changed rules in the pull request
adrs: [R-2026-12-31-avh, R-2026-12-28-26e, R-99]
skills: [r-plan, r-develop, r-python, r-shell, r-review]
roadmap: []
proposals: []
---

# Show changed rules in the pull request

## Plan

A pull request lists each ADR and each requirement row that the branch adds, changes, or removes, with the old and the new text, and `make merge-check` waits when a rule in force changes without the answer of the owner. Out of scope: shorter stage skills, a check of the glossary, the roadmap, or the proposals, and a new version of this collection.

- size: normal, because the change adds a target and a reason of the merge check, and it touches fewer than 20 files.
- boundary: `rule-changes.sh` of `r-record` alone reads the layout of the rules and compares them. `gh.mk` calls it for the description, and `merge-check.sh` calls it and compares the result with the lines of the history file. Neither of them reads a rule file.
- rule change: [R-2026-12-28-26e](../requirements/release.md#r-2026-12-28-26e), [R-99](../requirements/github-pipeline.md#r-99): "Only show changed rules", 2026-12-31. The owner chose this on a card. The text before it said that the pull request lists each changed rule with its old and new text, and that it waits when a rule in force changes or goes without the answer of the owner in the plan.

Questions and answers, from the code and from the merged pull requests:

- How often does a rule in force change? I compared the rules before and after each of 197 merged pull requests since 24 December 2026, in twelve repositories. In 44 of them the text of a rule in force lost or replaced a sentence. Most of these changes follow a request of the owner, and the rest follow a new path, port, or name.
- What does not wait? A new rule, a new sentence in a rule, another reason in `## Why`, `## Context`, or `## Alternatives`, a planned row, and a change of only links, format, or the order of sentences in one section.
- What about new words with the same meaning? No script can decide this. The reviewer compares the two texts, and the Review section names the rule and the difference in a line `same rule:`. This covers changed text only, and never a removed or a superseded rule.
- What about a superseded ADR? It passes when the answer of the owner names the old ADR or the ADR that supersedes it.
- How does the plan hold the answer? In a line `rule change:` with the ids and the words of the owner in quotation marks. A session cannot write the line without a quote, and the description shows it beside the two texts.
- How do an update of the skills and a release merge? They change no rule file, and the update job does not run `make merge-check`.
- Which edge cases exist? A row that moves to another file, a text with a pipe, a code block in an ADR, a description that is edited on the web page, a second run of the target, and a description that is longer than GitHub allows.

security: the script reads Git only, and it writes repository text into a description, inside a code block or with escaped HTML.
privacy: no personal data.
ux: the description shows one closed line for each rule, and a click opens the texts.
api: the new target `make rule-changes` and two line forms in the history file.
observability: each reason to wait names the rule ids and the form of the missing line.
performance: two calls of Git for each run, for all rule files.

## Develop

`rule-changes.sh` of `r-record` reads the ADRs and the requirement rows of two commits, compares them by id and by sentence, and prints the list or the changed rules in force. `make rule-changes` prints the list. `make pull-request` puts it into the description, and a second run renews it. `make merge-check` compares the changed rules with the lines `rule change:` and `same rule:` of the history file. `r-plan` asks for the answer and writes the first line. `r-reviewer` compares the old and the new text of each changed rule.

python: the language skill for the tests.
shell: the script and the makefiles. ShellCheck finds nothing in the two scripts. The script gives the same output with mawk, gawk, the awk of BusyBox, and the original awk that macOS has.

- Decided: a new sentence in a rule does not wait, because a new rule does not wait either. If wrong: an agent weakens a rule with a new exception. The list shows the sentence.
- Decided: a new wording with the same meaning passes with the line `same rule:` after the independent read, because every new path would else hold a pull request. If wrong: a reviewer overlooks a change of the meaning. The list shows both texts.
- Decided: a change of what a rule in force says is never small, because the owner has to answer. If wrong: a small change gets a longer plan.
- Decided: the list in the description stops at 30000 bytes of texts and 10000 bytes of titles, and it says how many rules are left out, because GitHub refuses a description that is too long. If wrong: the reader runs `make rule-changes`, which has no limit.

## Review

Not invoked yet.
