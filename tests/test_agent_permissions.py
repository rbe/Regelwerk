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
        self.assertIn("Bash(make test)", self.settings()["permissions"]["allow"])

    def test_it_needs_no_tool_image_of_the_project(self):
        """id: R-2027-01-02-zuj"""
        makefile = (self.root / "Makefile").read_text(encoding="utf-8")
        self.write("Makefile", "PYTHON_IMAGE = localhost/project-tools:1\n" + makefile)
        result = support.run_make(
            self.root, "-n", "agent-permissions", env=support.clean_env()
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("python:3.13-slim python3", result.stdout)
        self.assertNotIn("localhost/project-tools", result.stdout)

    def make_entries(self):
        allow = self.settings()["permissions"]["allow"]
        return [entry for entry in allow if entry.startswith("Bash(make")]

    def test_each_make_entry_is_one_exact_command(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, "{}")
        self.make("agent-permissions")
        safe = r"Bash\(make [a-z-]+( (TOPIC=all|WAIT=1|KIND=(R|W|ADR|P)))?\)"
        for entry in self.make_entries():
            self.assertRegex(entry, rf"^{safe}$")
        words = " ".join(self.make_entries())
        for name in (
            "OWNER_OK py apm npm go swift publish-container publish-tags login"
            " release-tag cleanup-container-versions cleanup-actions-artifacts"
            " install uninstall skills-update agent-permissions workflow-sync"
        ).split():
            self.assertNotRegex(words, rf"(^|[ (]){name}([ )=]|$)")

    def test_a_project_registers_its_own_targets(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, "{}")
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        self.write(
            "Makefile", f"override AGENT_TARGETS = demo-data test my_Test\n{include}"
        )
        self.assertEqual(self.make("agent-permissions").returncode, 0)
        entries = self.make_entries()
        self.assertEqual(entries.count("Bash(make demo-data)"), 1)
        self.assertEqual(entries.count("Bash(make test)"), 1)
        self.assertEqual(entries.count("Bash(make my_Test)"), 1)

    def test_only_a_makefile_registers_a_target(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, "{}")
        env = support.clean_env(TOOLS="host", AGENT_TARGETS="from-env")
        result = support.run_make(self.root, "agent-permissions", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Bash(make from-env)", self.make_entries())

    def test_an_entry_of_the_project_with_a_wildcard_stays_and_is_named(self):
        """id: R-2027-01-02-zuj"""
        self.write(SETTINGS, '{"permissions": {"allow": ["Bash(make:*)"]}}')
        result = self.make("agent-permissions")
        self.assertIn("Bash(make:*) in .claude/settings.json allows any", result.stdout)
        self.assertEqual(self.make_entries()[0], "Bash(make:*)")

    def test_a_name_that_is_no_target_or_always_asks_stops(self):
        """id: R-2027-01-02-zuj"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        for name in (
            "test:*",
            "ARGS=1",
            "-f",
            "*",
            "a; touch evil",
            "it's",
            "py",
            "all",
            "publish-container",
        ):
            with self.subTest(name=name):
                self.write(SETTINGS, "{}")
                self.write("Makefile", f"AGENT_TARGETS = {name}\n{include}")
                self.assertNotEqual(self.make("agent-permissions").returncode, 0)
                self.assertEqual((self.root / SETTINGS).read_text(), "{}")
                self.assertFalse((self.root / "evil").exists())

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
