#!/usr/bin/env python3
"""make test and make integration say how many tests a run skipped.

The outputs below come from real runs of each runner.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import support

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "r-project-setup" / "scripts" / "skipped-tests.sh"

OUTPUTS = {
    "unittest": ".s\n---\nRan 2 tests in 0.000s\n\nOK (skipped=1)\n",
    "unittest that failed": "Ran 3 tests in 0.1s\n\nFAILED (failures=1, skipped=1)\n",
    "pytest -q": ".s    [100%]\n1 passed, 1 skipped in 0.01s\n",
    "pytest": "test_x.py .s [100%]\n\n==== 1 passed, 1 skipped in 0.03s ====\n",
    "node --test as TAP": "TAP version 13\nok 1 - a\nok 2 - b # SKIP\n1..2\n# pass 1\n# skipped 1\n# todo 0\n",
    "node --test as spec": "ℹ pass 1\nℹ skipped 1\nℹ todo 0\n",
    "Vitest": " Test Files  1 passed (1)\n      Tests  1 passed | 1 skipped (2)\n",
    "Vitest in colour": "\x1b[2m      Tests \x1b[22m \x1b[32m1 passed\x1b[39m | \x1b[33m1 skipped\x1b[39m (2)\n",
    "Jest": "Test Suites: 1 passed, 1 total\nTests:       1 skipped, 1 passed, 2 total\n",
    "bats": "1..2\nok 1 a\nok 2 b # skip no container\n",
    "bats on a terminal": " - b (skipped: no container)\n\n2 tests, 0 failures, 1 skipped\n",
    "swift test": "Test Case 'OldTests.testSkip' skipped (0.0 seconds)\nTest Suite 'All tests' passed at 2027-01-01 18:16:57.479\n\t Executed 2 tests, with 1 test skipped and 0 failures (0 unexpected) in 0.001 (0.001) seconds\n✔ Test run with 1 test in 0 suites passed after 0.001 seconds.\n",
    "swift test with Swift Testing": '➜ Test later() skipped: "later"\n✔ Test a() passed after 0.001 seconds.\n✔ Test run with 2 tests in 0 suites passed after 0.001 seconds.\n',
    "go test -v": "--- PASS: TestA (0.00s)\n--- SKIP: TestB (0.00s)\nPASS\nok  \tx\t0.003s\n",
}

SUITE = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<testsuite name="XTest" tests="3" skipped="{}" failures="0" errors="0">\n'
    "</testsuite>\n"
)


# No test was skipped, but a name holds the word.
NAMES_WITH_SKIPPED = (
    '◇ Test "A file is skipped." started.\n✔ Test "A file is skipped." passed after 0.001 seconds.\n✔ Test run with 1 test in 0 suites passed after 0.001 seconds.\n',
    "✔ Test a row is skipped: no id (0.5ms)\nℹ skipped 0\n",
)


class SkippedTestsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def count(self, output):
        """What the script prints for the output of a run that began at time 1000."""
        (self.root / "log").write_text(output, encoding="utf-8")
        start = self.root / "start"
        start.touch()
        os.utime(start, (1000, 1000))
        result = subprocess.run(
            ["sh", str(SCRIPT), "log", "start"],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def test_a_test_name_with_the_word_skipped_is_no_skipped_test(self):
        """id: R-2026-12-29-9d8"""
        for output in NAMES_WITH_SKIPPED:
            with self.subTest(output=output):
                self.assertEqual(self.count(output), "0")

    def suite(self, folder, skipped, written_at):
        """A JUnit file of Gradle, written at the given time."""
        path = self.root / folder / "TEST-XTest.xml"
        path.parent.mkdir(parents=True)
        path.write_text(SUITE.format(skipped), encoding="utf-8")
        os.utime(path, (written_at, written_at))

    def test_each_runner_names_its_skipped_test(self):
        """id: R-2026-12-29-9d8"""
        for runner, output in OUTPUTS.items():
            with self.subTest(runner):
                self.assertEqual(self.count(output), "1")

    def test_a_run_without_a_skipped_test_counts_zero(self):
        """id: R-2026-12-29-9d8"""
        for output in ("OK\n", "3 passed in 0.1s\n", "1..1\nok 1 a\n", "# skipped 0\n"):
            with self.subTest(output):
                self.assertEqual(self.count(output), "0")

    def test_two_runners_in_one_log_add_up(self):
        """id: R-2026-12-29-9d8"""
        for first, second in (
            ("pytest", "Vitest"),
            ("bats", "node --test as TAP"),
            ("node --test as TAP", "bats"),
            ("bats", "node --test as spec"),
        ):
            with self.subTest(f"{first}, {second}"):
                self.assertEqual(self.count(OUTPUTS[first] + OUTPUTS[second]), "2")

    def test_a_run_that_names_no_result_is_unknown(self):
        """id: R-2026-12-29-9d8"""
        for output in ("", "ok  \tx\t0.003s\n", "BUILD SUCCESSFUL in 1s\n"):
            with self.subTest(output):
                self.assertEqual(self.count(output), "unknown")

    def test_gradle_counts_only_the_results_of_this_run(self):
        """id: R-2026-12-29-9d8"""
        self.suite("server/build/test-results/test", 2, written_at=2000)
        self.suite("office/build/test-results/test", 5, written_at=500)
        self.suite("node_modules/x/test-results", 7, written_at=2000)
        self.assertEqual(self.count("BUILD SUCCESSFUL in 1s\n"), "2")

    def test_a_gradle_task_that_was_up_to_date_makes_the_number_a_minimum(self):
        """id: R-2026-12-29-9d8"""
        self.suite("server/build/test-results/test", 2, written_at=2000)
        log = "> Task :server:compileTestJava UP-TO-DATE\n> Task :server:test\n"
        self.assertEqual(self.count(log), "2")
        for task in (":office:test UP-TO-DATE", ":office:containerTests FROM-CACHE"):
            with self.subTest(task):
                self.assertEqual(self.count(f"{log}> Task {task}\n"), "at least 2")

    def test_a_gradle_run_that_was_all_up_to_date_is_at_least_zero(self):
        """id: R-2026-12-29-9d8"""
        self.assertEqual(self.count("> Task :test UP-TO-DATE\n"), "at least 0")

    def make(self, target, ci=False, exit_code=0):
        """Runs a target of a project whose tests skip one test."""
        shutil.copytree(
            ROOT / "skills", self.root / ".claude" / "skills", dirs_exist_ok=True
        )
        (self.root / "Makefile").write_text(
            f"INTEGRATION_CMD = @echo 'OK (skipped=1)'; exit {exit_code}\n"
            "LINT_CMD = @echo 'OK (skipped=1)'\n"
            "include .claude/skills/r-project-setup/project.mk\n",
            encoding="utf-8",
        )
        env = support.clean_env("CI", "LOG_QUIET", "REGELWERK_LOG")
        if ci:
            env["CI"] = "true"
        return support.run_make(self.root, target, env=env)

    def test_the_result_line_of_a_test_target_names_the_number(self):
        """id: R-2026-12-29-9d8"""
        result = self.make("integration")
        self.assertRegex(
            result.stdout,
            r"\Aintegration: passed in \d+ s\. Skipped tests: 1\. "
            r"Log: build/logs/integration\.log \(1 lines\)\.\n\Z",
        )
        self.assertEqual(
            [path.name for path in (self.root / "build/logs").iterdir()],
            ["integration.log"],
        )

    def test_the_line_of_a_failed_test_target_names_the_number(self):
        """id: R-2026-12-29-9d8"""
        result = self.make("integration", exit_code=1)
        self.assertRegex(
            result.stderr,
            r"integration: failed with exit \d+ .* Skipped tests: 1\. Log",
        )

    def test_a_failed_search_for_gradle_results_keeps_the_count_of_the_log(self):
        """id: R-2026-12-29-9d8"""
        tools = self.root / "bin"
        tools.mkdir()
        find = tools / "find"
        find.write_text(
            "#!/bin/sh\necho 'find: denied' >&2\nexit 1\n", encoding="utf-8"
        )
        find.chmod(0o755)
        path = f"{tools}{os.pathsep}{os.environ['PATH']}"
        with mock.patch.dict(os.environ, PATH=path):
            self.assertEqual(self.count("OK (skipped=1)\n"), "1")

    def test_the_summary_of_a_test_target_names_the_number_in_ci(self):
        """id: R-2026-12-29-9d8"""
        self.make("integration", ci=True)
        summary = self.root / "build/summaries/integration.md"
        self.assertIn("Skipped tests: 1.", summary.read_text(encoding="utf-8"))

    def test_another_target_does_not_name_skipped_tests(self):
        """id: R-2026-12-29-9d8"""
        self.assertNotIn("Skipped tests", self.make("lint").stdout)


if __name__ == "__main__":
    unittest.main()
