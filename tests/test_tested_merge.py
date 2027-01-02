#!/usr/bin/env python3
"""ci-scope after a merge to the default branch, with a real Git repository."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "skills/r-github-pipeline/templates/ci.yml"

# Stands in for gh run list: a run passed for each commit in $PASSED. With
# --event push, only for a commit in $PASSED_PUSH.
FAKE_GH = """#!/bin/sh
echo "$@" >> "$GH_LOG"
passed="$PASSED"
case "$*" in *"--event push"*) passed="$PASSED_PUSH" ;; esac
while [ $# -gt 0 ]; do if [ "$1" = --commit ]; then sha=$2; fi; shift; done
case " $passed " in *" $sha "*) result=success ;; *) result=failure ;; esac
printf 'CI\\tcompleted\\t%s\\thttps://example.invalid/run\\n' "$result"
"""


class TestedMerge(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")
        self.write(".gitignore", "build/\n.claude/\n")
        self.git("init", "-q", "-b", "main")
        self.commit("project")
        self.before = self.head()
        self.git("checkout", "-q", "-b", "task")
        self.write("a.txt", "a\n")
        self.commit("work")
        self.branch = self.head()
        self.git("checkout", "-q", "main")
        self.path = support.fake_tool(self.root / "bin", "gh", FAKE_GH)

    def write(self, name, text):
        (self.project / name).write_text(text, encoding="utf-8")

    def git(self, *args):
        return support.git(self.project, *args, author="t")

    def commit(self, message):
        self.git("add", "--", ".")
        self.git("commit", "-q", "-m", message)

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def merge(self):
        self.git("merge", "-q", "--no-ff", "-m", "merge", "task")

    def scope(self, passed=None, **extra):
        """The outputs of ci-scope, and its summary."""
        output = self.root / "output"
        output.write_text("", encoding="utf-8")
        passed = self.branch if passed is None else passed
        settings = {
            "PASSED": passed,
            "PASSED_PUSH": passed,
            "CI_BEFORE": self.before,
            "GITHUB_EVENT_NAME": "push",
            "GITHUB_REF_NAME": "main",
            "SDLC_DEFAULT_BRANCH": "main",
            **extra,
        }
        env = support.git_env(
            "t",
            PATH=self.path,
            TOOLS="host",
            GH_TOKEN="t",
            GH_REPO="o/r",
            GH_LOG=str(self.root / "gh.log"),
            GITHUB_OUTPUT=str(output),
            **settings,
        )
        result = support.run_make(self.project, "ci-scope", env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = output.read_text(encoding="utf-8").splitlines()
        summary = (self.project / "build/summaries/ci-scope.md").read_text()
        return dict(line.split("=") for line in lines), summary

    def assert_runs(self, **extra):
        outputs, summary = self.scope(**extra)
        self.assertEqual(outputs["tested"], "false")
        self.assertIn("setup, build, and test run", summary)

    def test_a_merge_of_a_tested_branch_skips_the_tests_and_keeps_setup(self):
        """id: R-2027-01-02-8xf"""
        self.merge()
        outputs, summary = self.scope()
        self.assertEqual(outputs["tested"], "true")
        self.assertEqual(outputs["board-only"], "false")
        self.assertIn(
            "build and test skip, because the merge commit has the same", summary
        )

    def test_every_doubt_runs_the_jobs(self):
        """id: R-2027-01-02-8xf"""
        self.merge()
        for extra in (
            {"passed": ""},
            {"PASSED_PUSH": ""},
            {"AUTO_PUBLISH": "true"},
            {"GITHUB_REF_NAME": "task"},
            {"GITHUB_EVENT_NAME": "workflow_dispatch"},
        ):
            with self.subTest(extra=extra):
                self.assert_runs(**extra)

    def test_a_commit_that_is_no_merge_runs_the_jobs(self):
        """id: R-2027-01-02-8xf"""
        self.write("b.txt", "b\n")
        self.commit("direct")
        self.assert_runs(passed=f"{self.head()} {self.branch}")

    def test_a_merge_with_other_files_than_the_branch_runs_the_jobs(self):
        """id: R-2027-01-02-8xf"""
        self.write("b.txt", "b\n")
        self.commit("another merge")
        self.merge()
        self.assert_runs()

    def test_a_board_push_skips_setup_too_also_with_auto_publish(self):
        """id: R-123"""
        (self.project / "docs/history").mkdir(parents=True)
        self.write("docs/history/H-1.md", "text\n")
        self.commit("board")
        outputs, _summary = self.scope(passed=self.before, AUTO_PUBLISH="true")
        self.assertEqual(outputs["tested"], "true")
        self.assertEqual(outputs["board-only"], "true")

    def test_the_jobs_of_the_template_read_tested(self):
        """id: R-2027-01-02-8xf"""
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("tested: ${{ steps.scope.outputs.tested }}", text)
        self.assertIn("AUTO_PUBLISH: ${{ vars.AUTO_PUBLISH }}", text)
        for job in ("build", "test", "docs"):
            body = text.split(f"\n  {job}:\n")[1].split("runs-on:")[0]
            self.assertIn("needs.setup.outputs.tested != 'true'", body, job)

    def test_the_release_tag_of_this_collection_follows_a_tested_merge(self):
        """id: R-2027-01-02-8xf"""
        text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        job = text.split("\n  test:\n")[1].split("\n  release-tag:\n")[0]
        self.assertNotIn("\n    if:", job)
        steps = job.split("run: make ci-scope\n")[1].split("      - ")[1:]
        self.assertEqual(len(steps), 5)
        for step in steps:
            self.assertTrue(
                step.startswith("if: steps.scope.outputs.tested != 'true'"), step
            )


if __name__ == "__main__":
    unittest.main()
