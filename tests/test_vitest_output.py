#!/usr/bin/env python3
"""The Vitest commands of node.mk print little and keep the details in files."""

import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
NODE_MK = ROOT / "skills" / "r-node" / "node.mk"
PROJECT_MK = ROOT / "skills" / "r-project-setup" / "project.mk"

QUIET = "--reporter=minimal --reporter=junit --outputFile.junit="
TOTALS = (
    "--coverage.reporter=lcov --coverage.reporter=json-summary"
    " --coverage.reporter=text-summary"
)

# Stands in for $(NODE) and for diff-cover: records the arguments.
RECORDER = """#!/bin/sh
echo "$@" >> "$CALL_LOG"
exit "${NODE_EXIT:-0}"
"""


class VitestOutput(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        support.script(self.project / "recorder", RECORDER)
        self.log = self.project / "calls.log"

    def tearDown(self):
        self.tmp.cleanup()

    def run_recipe(self, variable, before="", node_exit="0"):
        (self.project / "Makefile").write_text(
            f"NODE = ./recorder\n{before}include {PROJECT_MK}\ninclude {NODE_MK}\n"
            "DIFF_COVER = sh -c './recorder diff-cover $$REPORT'\n"
            f"check:\n\t@$({variable})\n",
            encoding="utf-8",
        )
        env = support.clean_env("TOOLS", CALL_LOG=str(self.log), NODE_EXIT=node_exit)
        return support.run_make(self.project, "check", env=env)

    def calls(self):
        return self.log.read_text(encoding="utf-8").splitlines()

    def test_test_passes_the_quiet_reporter_and_the_report_file(self):
        """id: R-2027-01-02-x2y"""
        result = self.run_recipe("VITEST_TEST")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [f"npm test -- --coverage {QUIET}build/test-results/vitest.xml {TOTALS}"],
        )

    def test_coverage_passes_the_reporters_of_the_totals_and_the_summary(self):
        """id: R-2027-01-02-x2y"""
        result = self.run_recipe("VITEST_COVERAGE")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                f"npm test -- --coverage {QUIET}build/test-results/vitest.xml {TOTALS}",
                "diff-cover build/coverage/lcov.info",
            ],
        )

    def test_a_failed_test_fails_both_recipes(self):
        """id: R-2027-01-02-x2y"""
        for variable in ("VITEST_TEST", "VITEST_COVERAGE"):
            with self.subTest(variable=variable):
                self.log.unlink(missing_ok=True)
                result = self.run_recipe(variable, node_exit="1")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(len(self.calls()), 1)

    def test_a_project_sets_the_path_of_the_report(self):
        """id: R-2027-01-02-x2y"""
        result = self.run_recipe("VITEST_TEST", "VITEST_REPORT = out/ui.xml\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(), [f"npm test -- --coverage {QUIET}out/ui.xml {TOTALS}"]
        )

    def test_the_coverage_arguments_of_a_project_win(self):
        """id: R-2027-01-02-x2y"""
        result = self.run_recipe("VITEST_COVERAGE", "VITEST_COVERAGE_ARGS = --own\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(" --own", self.calls()[0])
        self.assertNotIn("text-summary", self.calls()[0])


if __name__ == "__main__":
    unittest.main()
