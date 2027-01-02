#!/usr/bin/env python3
"""make coverage uses the test run of make test again (contract.mk)."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
REPORT = "build/coverage/lcov.info"
MAKEFILE = f"""\
TEST_RUN = echo "run $(ARGS)" >> runs.log; echo it\\'s, done; sh tests.sh; echo report > {REPORT}
TEST_CMD = $(call COVERED_RUN,{REPORT},$(TEST_RUN))
COVERAGE_CMD = set -eu; \\
\t$(call COVERED_ONCE,{REPORT},$(TEST_RUN)); \\
\tcp {REPORT} build/coverage/diff.md
include .claude/skills/r-project-setup/project.mk
"""


class CoveredTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        self.write("Makefile", MAKEFILE)
        self.write(".gitignore", "build/\nruns.log\n.claude/\n")
        self.write("tests.sh", "exit 0\n")
        support.git(self.root, "init", "-q", "-b", "main")
        support.git(self.root, "add", "--", ".")
        support.git(self.root, "commit", "-q", "-m", "project", author="t")

    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def make(self, target, *args):
        """Runs the recipe of a contract target without its other checks."""
        goal = f"_contract-{target}"
        return support.run_make(self.root, goal, *args, env=support.git_env("t"))

    def passes(self, *args):
        result = self.make(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def runs(self):
        log = self.root / "runs.log"
        return len(log.read_text().splitlines()) if log.exists() else 0

    def test_coverage_after_test_runs_no_test_again(self):
        """id: R-2027-01-02-4n4"""
        self.passes("test")
        output = self.passes("coverage")
        self.assertEqual(self.runs(), 1)
        self.assertTrue((self.root / "build/coverage/diff.md").is_file())
        self.assertIn("the tests already passed on these files", output)

    def test_a_changed_file_a_lost_report_or_another_command_runs_the_tests(self):
        """id: R-2027-01-02-4n4"""
        changes = (
            lambda: self.write("new.txt", "new\n"),
            lambda: self.write("tests.sh", "exit 0 # changed\n"),
            lambda: (self.root / REPORT).unlink(),
            lambda: self.write(REPORT, "the report of another run\n"),
        )
        for number, change in enumerate(changes, 1):
            self.passes("test")
            change()
            self.passes("coverage")
            self.assertEqual(self.runs(), 2 * number)
        self.passes("test", "ARGS=one_file")
        self.passes("coverage")
        self.assertEqual(self.runs(), 10)

    def test_test_always_runs_the_tests(self):
        """id: R-2027-01-02-4n4"""
        self.passes("test")
        self.passes("test")
        self.assertEqual(self.runs(), 2)

    def test_a_failed_test_fails_both_targets_and_leaves_no_proof(self):
        """id: R-2027-01-02-4n4"""
        self.passes("test")
        self.write("tests.sh", "exit 3\n")
        self.assertNotEqual(self.make("test").returncode, 0)
        self.assertNotEqual(self.make("coverage").returncode, 0)
        self.assertFalse((self.root / f"{REPORT}.run").exists())
        self.assertEqual(self.runs(), 3)

    def test_a_failure_counts_when_another_command_follows(self):
        """id: R-2027-01-02-4n4"""
        recipe = f"$(call COVERED_RUN,{REPORT},$(TEST_RUN)) && echo next"
        self.write("Makefile", MAKEFILE + f"_contract-chain:\n\t@{recipe}\n")
        self.write("tests.sh", "exit 3\n")
        result = self.make("chain")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("next", result.stdout)
        self.assertFalse((self.root / f"{REPORT}.run").exists())

    def test_a_run_that_writes_no_report_leaves_no_proof(self):
        """id: R-2027-01-02-4n4"""
        self.passes("test")
        self.passes("test", "TEST_RUN=true")
        self.assertFalse((self.root / REPORT).exists())
        self.assertFalse((self.root / f"{REPORT}.run").exists())

    def test_a_python_run_without_a_test_fails(self):
        """id: R-2027-01-02-4n4"""
        scripts = ROOT / "skills/r-project-report/scripts"
        code = "import unittest, cover_tests as c; print(c.exit_code(unittest.TestResult()))"
        result = subprocess.run(
            [sys.executable, "-c", code], cwd=scripts, capture_output=True, text=True
        )
        self.assertEqual(result.stdout, "5\n", result.stderr)

    def test_outside_git_coverage_runs_the_tests(self):
        """id: R-2027-01-02-4n4"""
        shutil.rmtree(self.root / ".git")
        recipe = f"_contract-twice:\n\t@$(call COVERED_ONCE,{REPORT},$(TEST_RUN))\n"
        self.write("Makefile", MAKEFILE + recipe)
        self.passes("twice")
        self.passes("twice")
        self.assertEqual(self.runs(), 2)


if __name__ == "__main__":
    unittest.main()
