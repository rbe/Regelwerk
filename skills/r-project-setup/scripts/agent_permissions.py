#!/usr/bin/env python3
"""Let the agent run make and reading Git commands without a question.

Adds the missing entries of ALLOWED to permissions.allow in
.claude/settings.json. It keeps every other setting, and it removes nothing.
An entry of the project in permissions.deny or permissions.ask wins over
these entries. git diff, git log, and git show have no entry, because their
option --output writes a file.
"""

import json
import sys
from pathlib import Path

SETTINGS = Path(".claude/settings.json")
ALLOWED = [
    "Bash(make:*)",
    "Bash(git status:*)",
    "Bash(git blame:*)",
    "Bash(git ls-files:*)",
    "Bash(git rev-parse:*)",
    "Bash(git merge-base:*)",
    "Bash(git branch --show-current)",
]


def with_permissions(settings: dict) -> dict:
    """The settings with each entry of ALLOWED, in a new object."""
    permissions = dict(settings.get("permissions", {}))
    allow = list(permissions.get("allow", []))
    allow += [entry for entry in ALLOWED if entry not in allow]
    return {**settings, "permissions": {**permissions, "allow": allow}}


def main() -> int:
    if not SETTINGS.is_file():
        print(f"agent-permissions: {SETTINGS} does not exist. Nothing changed.")
        return 0
    try:
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"agent-permissions: {SETTINGS} is no JSON: {error}", file=sys.stderr)
        return 1
    wanted = with_permissions(settings)
    if wanted == settings:
        print(f"agent-permissions: {SETTINGS} has every entry. Nothing changed.")
        return 0
    text = json.dumps(wanted, indent=2, ensure_ascii=False) + "\n"
    SETTINGS.write_text(text, encoding="utf-8")
    print(f"agent-permissions: {SETTINGS} allows make and reading Git commands.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
