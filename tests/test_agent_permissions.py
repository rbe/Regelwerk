#!/usr/bin/env python3
"""agent-permissions of skills.mk, and its run in workflow-sync."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ".claude/settings.json"


class AgentPermissions(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")

    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def make(self, target):
        return support.run_make(self.root, target, env=support.clean_env(TOOLS="host"))

    def settings(self):
        return json.loads((self.root / SETTINGS).read_text(encoding="utf-8"))

    def test_the_entries_come_in_once_and_every_other_setting_stays(self):
        """id: R-2027-01-02-zuj"""
        hooks = {"PreToolUse": [{"matcher": "Bash", "hooks": []}]}
        ask = ["Bash(make publish-container:*)"]
        own = {"allow": ["Bash(ls:*)", "Bash(make:*)"], "ask": ask}
        self.write(SETTINGS, json.dumps({"hooks": hooks, "permissions": own}))
        for target in ("agent-permissions", "workflow-sync"):
            result = self.make(target)
            self.assertEqual(result.returncode, 0, result.stderr)
            settings = self.settings()
            allow = settings["permissions"]["allow"]
            self.assertEqual(settings["hooks"], hooks)
            self.assertEqual(settings["permissions"]["ask"], ask)
            self.assertEqual(allow[:2], ["Bash(ls:*)", "Bash(make:*)"])
            self.assertEqual(len(allow), len(set(allow)))
            self.assertIn("Bash(git status:*)", allow)
            for command in ("diff", "log", "show"):
                self.assertNotIn(f"Bash(git {command}:*)", allow)
        self.assertIn("has every entry", result.stdout)

    def test_workflow_sync_adds_the_entries(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, "{}")
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bash(make:*)", self.settings()["permissions"]["allow"])

    def test_no_entry_lets_git_write(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, "{}")
        self.make("agent-permissions")
        text = json.dumps(self.settings())
        for command in ("push", "commit", "reset", "checkout", "git:*", "branch:*"):
            self.assertNotIn(command, text)

    def test_without_the_file_nothing_changes_and_a_broken_file_stops(self):
        """id: R-2027-01-02-zuj"""
        for target in ("agent-permissions", "workflow-sync"):
            self.assertEqual(self.make(target).returncode, 0)
            self.assertFalse((self.root / SETTINGS).exists())
        self.write(SETTINGS, "{")
        result = self.make("agent-permissions")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("is no JSON", result.stderr)
        self.assertEqual((self.root / SETTINGS).read_text(), "{")


if __name__ == "__main__":
    unittest.main()
