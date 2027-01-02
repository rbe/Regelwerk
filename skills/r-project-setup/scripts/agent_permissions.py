#!/usr/bin/env python3
"""Let the agent run registered Make targets and reading Git commands.

Adds the missing entries to permissions.allow in .claude/settings.json. It
keeps every other setting, and it removes nothing. An entry of the project in
permissions.deny or permissions.ask wins over these entries.

Each entry for make is one exact command. So a target that is not registered,
another variable, or another makefile still asks the owner. An entry with a
wildcard, such as Bash(make test:*), would allow every command, because the
value of a variable can hold one. The arguments are the targets that the
project registers in AGENT_TARGETS.

git diff, git log, and git show have no entry, because their option --output
writes a file.
"""

import json
import re
import sys
from pathlib import Path

SETTINGS = Path(".claude/settings.json")
TARGET = re.compile(r"[a-z0-9][a-z0-9-]*")

# No target here publishes an image, sets a tag, deletes on GitHub, installs on
# the machine, or takes a command in ARGS. pull-request-merge merges only when
# CI and merge-check passed. OWNER_OK=1 is another command, so it asks.
MAKE_COMMANDS = (
    """
gates gates-check editorconfig format format-fix lint test integration coverage
test-changed check-docs setup build docs image image-ci pod-test run stop
doctor help version toon toon-check ids links links-check test-ids roadmap
board-check board-numbers rule-changes history-check project-gaps
project-report workflow-check merge-check pull-request pull-request-merge
ci-status ci-log
""".split()
    + [
        "help TOPIC=all",
        "ci-status WAIT=1",
        "pull-request-merge WAIT=1",
        "id KIND=R",
        "id KIND=W",
        "id KIND=ADR",
        "id KIND=P",
    ]
)
GIT_ENTRIES = [
    "Bash(git status:*)",
    "Bash(git blame:*)",
    "Bash(git ls-files:*)",
    "Bash(git rev-parse:*)",
    "Bash(git merge-base:*)",
    "Bash(git branch --show-current)",
]


def entries(project_targets: list[str]) -> list[str]:
    """The entries of this collection and of the targets of the project."""
    commands = [*MAKE_COMMANDS, *project_targets]
    return [f"Bash(make {command})" for command in commands] + GIT_ENTRIES


def with_permissions(settings: dict, wanted: list[str]) -> dict:
    """The settings with each wanted entry, in a new object."""
    permissions = dict(settings.get("permissions", {}))
    allow = list(permissions.get("allow", []))
    allow += [entry for entry in dict.fromkeys(wanted) if entry not in allow]
    return {**settings, "permissions": {**permissions, "allow": allow}}


def main(project_targets: list[str]) -> int:
    for target in project_targets:
        if not TARGET.fullmatch(target):
            print(
                f"agent-permissions: AGENT_TARGETS holds {target}, which is no"
                " target name. Nothing changed.",
                file=sys.stderr,
            )
            return 1
    if not SETTINGS.is_file():
        print(f"agent-permissions: {SETTINGS} does not exist. Nothing changed.")
        return 0
    try:
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"agent-permissions: {SETTINGS} is no JSON: {error}", file=sys.stderr)
        return 1
    wanted = with_permissions(settings, entries(project_targets))
    if wanted == settings:
        print(f"agent-permissions: {SETTINGS} has every entry. Nothing changed.")
        return 0
    text = json.dumps(wanted, indent=2, ensure_ascii=False) + "\n"
    SETTINGS.write_text(text, encoding="utf-8")
    print(
        f"agent-permissions: {SETTINGS} allows the registered targets and reading Git commands."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
