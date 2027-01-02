#!/usr/bin/env python3
"""merge-check and pull-request-merge of gh.mk against a fake GitHub CLI."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

# CHECKS holds one check run for each line: name, start, status, result, id.
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
tab=$(printf '\\t')
case "$*" in
    *"/pulls?head="*) printf '9\\t%s\\n' "${PULL_HEAD:-$(git rev-parse HEAD)}" ;;
    *"/annotations"*) printf '%s\\n' "$ANNOTATION" ;;
    *"/check-runs?"*) printf '%s\\n' "$CHECKS" | tr ',' "$tab" ;;
    *"-X PUT"*"/pulls/9/merge"*) echo "Pull Request successfully merged" ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""

PASSED = "test,2026-12-28T10:00:00Z,completed,success,1"
FAILED = "test,2026-12-28T10:00:00Z,completed,failure,1"
BILLING = (
    "The job was not started because recent account payments have failed"
    " or your spending limit needs to be increased."
)
COVERED = "- src/a&#46;py (80.0%): Missing lines 3-4\n- **Total**: 10 lines\n- **Missing**: 2 lines\n- **Coverage**: 80%\n"
BASE_SOURCE = "print(0)\n"
REGRESSION = "regression: none, this change fixes no fault."
PROVEN = "- plan: proven: the export has a header, by test_header."
PLAN = "The export has a header.\n\n- size: normal, because the route is public.\n- boundary: src/a.py owns the export."
REVIEW = f"{PROVEN}\n\n{REGRESSION}"


class MergeCheck(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")
        self.write(".gitignore", "build/\n")
        self.write(
            "tests/test_a.py",
            "def test_one():\n    pass\n\n\ndef test_two():\n    pass\n",
        )
        self.write("tests/test_b.py", "def test_three():\n    pass\n")
        self.write("src/a.py", BASE_SOURCE)
        self.git("init", "-q", "-b", "main")
        self.git("add", "--", ".")
        self.git("commit", "-q", "-m", "project")
        self.git("checkout", "-q", "-b", "task")
        self.path = support.fake_tool(self.root / "bin", "gh", FAKE_GH)
        self.gh_log = self.root / "gh.log"

    def write(self, relative, text):
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args):
        return support.git(self.project, *args, author="t")

    def commit(self, files=None, review=REVIEW, coverage=COVERED, plan=PLAN):
        """Commits a reviewed change, stamps it as make gates does, and closes the task."""
        history = "docs/history/H-2026-12-28-task.md"
        self.write("src/a.py", "print(1)\n")
        self.write(history, f"## Plan\n\n{plan}\n\n## Review\n\n{review}\n")
        for name, text in (files or {}).items():
            self.write(name, text)
        self.git("add", "-A", "--", ".")
        self.git("commit", "-q", "-m", "work")
        self.write("build/coverage/diff.md", coverage)
        self.write("build/gates.ok", self.git("rev-parse", "HEAD^{tree}"))
        self.git("rm", "-q", "--", history)
        self.git("commit", "-q", "-m", "close")

    def make(self, *targets, **extra):
        env = support.git_env(
            "t",
            PATH=self.path,
            TOOLS="host",
            GH_TOKEN="t",
            GH_REPO="o/r",
            GH_LOG=str(self.gh_log),
            **extra,
        )
        return support.run_make(self.project, *targets, env=env)

    def assert_waits(self, reason, *arguments):
        result = self.make("merge-check", *arguments)
        self.assertNotEqual(result.returncode, 0)
        lines = [x for x in result.stdout.splitlines() if x.startswith("merge-check:")]
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertIn(reason, lines[0])

    def assert_passes(self, *arguments):
        result = self.make("merge-check", *arguments)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("nothing waits for the owner", result.stdout)

    def merged(self):
        return self.gh_log.exists() and "-X PUT" in self.gh_log.read_text()

    def test_a_reviewed_and_closed_change_waits_for_nothing(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        self.assert_passes()

    def test_a_change_after_the_gates_waits(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        self.write("src/a.py", "print(2)\n")
        self.git("commit", "-q", "-m", "late", "--", "src/a.py")
        self.assert_waits("make gates did not pass for this commit")

    def test_a_file_that_is_not_committed_waits(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        self.write("src/b.py", "print(2)\n")
        self.assert_waits("not committed")

    def test_a_workflow_or_an_api_contract_waits(self):
        """id: R-2026-12-28-26e"""
        for name in (
            ".github/workflows/ci.yml",
            "shared/openapi.json",
            "openapi.yaml",
        ):
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: "{}\n"})
                self.assert_waits(name)
                self.assert_passes("MERGE_HOLD_FILES=other/")

    def test_an_openapi_file_with_only_a_new_version_passes(self):
        """id: R-2026-12-28-26e"""
        contract = (
            '{{\n  "info": {{\n    "version": "{}"\n  }},\n  "paths": {{{}}}\n}}\n'
        )
        yaml = "info:\n  title: a\n  version: {}\npaths: {}\n"
        workflow = "on: push\nversion: {}\n"
        self.start_from(
            {
                "shared/openapi.json": contract.format("1.0.0", ""),
                "openapi.yaml": yaml.format("1.0.0", "{}"),
                ".github/workflows/openapi.yml": workflow.format("1.0"),
            }
        )
        self.commit(
            {
                "shared/openapi.json": contract.format("1.1.0", ""),
                "openapi.yaml": yaml.format("1.1.0", "{}"),
            }
        )
        self.assert_passes()
        for name, text in (
            ("shared/openapi.json", contract.format("1.1.0", '"/a": {}')),
            ("shared/openapi.json", contract.format("1.0.0", '"/a": {}')),
            ("openapi.yaml", yaml.format("1.1.0", "{a: 1}")),
            (".github/workflows/openapi.yml", workflow.format("1.1")),
        ):
            with self.subTest(name=name, text=text):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: text})
                self.assert_waits(f"files that wait: {name}")

    def test_another_line_version_of_an_openapi_file_waits(self):
        """id: R-2026-12-28-26e"""
        start = "info:\n  version: 1.0.0\npaths:\n  /a:\n    version: 1\n"
        body = '{\n  "info": {\n    "version": "1"\n  },\n  "x": {\n    "version": "1"\n  }\n}\n'
        skill = ".claude/skills/r-x/openapi.yaml"
        names = ("openapi.yaml", "openapi/compose.yaml", skill)
        self.start_from({"a.openapi.json": body, **dict.fromkeys(names, start)})
        new = start.replace("1.0.0", "1.1.0")
        for name, text in (
            ("openapi.yaml", start.replace("version: 1\n", "version: 2\n")),
            ("openapi.yaml", start.replace("  version: 1.0.0", "version: 1.0.0")),
            ("openapi.yaml", start.replace("  version: 1.0.0\n", "") + "    v: 1\n"),
            ("openapi.yaml", start.replace("1.0.0", '"1.0.0')),
            ("a.openapi.json", body.replace('"1"\n  }\n}', '"2"\n  }\n}')),
            (skill, new),
        ):
            with self.subTest(name=name, text=text):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: text})
                self.assert_waits(f"files that wait: {name}")
        self.git("checkout", "-q", "-B", "task", "main")
        self.commit({"openapi/compose.yaml": new})
        self.assert_waits(
            "files that wait: openapi/compose.yaml", "MERGE_HOLD_FILES=openapi/"
        )

    def test_a_change_of_its_own_settings_waits(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        for line in (
            "override MERGE_COVERAGE_MIN = 0\n",
            "export MERGE_WITHOUT_CI = 1\n",
            "MERGE_HOLD_FILES = \\\n  .github/workflows/\n",
            "BOARD_FILES = docs/history/ src/\n",
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({"Makefile": line + include})
                self.assert_waits("alters a setting of merge-check")

    def test_a_removed_continuation_line_of_a_setting_waits(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        start = "MERGE_HOLD_FILES = .github/workflows/ \\\n"
        self.git("checkout", "-q", "main")
        self.write("Makefile", f"{start}  src/ \\\n  api/\n{include}")
        self.git("commit", "-q", "-m", "hold", "--", "Makefile")
        self.git("checkout", "-q", "-B", "task", "main")
        self.commit({"Makefile": f"{start}  api/\n{include}"})
        self.assert_waits("alters a setting of merge-check")

    def start_from(self, files):
        """Puts files on the default branch and starts the task again."""
        self.git("checkout", "-q", "main")
        for name, text in files.items():
            self.write(name, text)
        self.git("add", "--", *files)
        self.git("commit", "-q", "-m", "start")
        self.git("checkout", "-q", "-B", "task", "main")

    def test_a_changed_rule_in_force_waits_for_the_answer_of_the_owner(self):
        """id: R-2026-12-31-avh"""
        name = "docs/adr/ADR-0001.md"
        rule = "---\nid: ADR-0001\ntitle: Port\nstatus: Accepted\n---\n\n## Rule\n\nUse port {}.\n"
        self.start_from({name: rule.format(1)})
        changed = {name: rule.format(2)}
        answer = '- rule change: {}: "{}", 2026-12-31.'
        for line, passes in (
            ("", False),
            (answer.format("ADR-0001", ""), False),
            (answer.format("ADR-0001", "<words>"), False),
            (answer.format("ADR-0002", "Take port 2"), False),
            ("- rule change: ADR-0001: the owner agreed.", False),
            (answer.format("ADR-0001", "Take port 2"), True),
            (answer.format("[ADR-0001](../adr/ADR-0001.md)", "Take port 2"), True),
            (answer.format("R-2, ADR-0001", "Take port 2"), True),
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(changed, plan=f"{PLAN}\n{line}")
                if passes:
                    self.assert_passes()
                else:
                    self.assert_waits("owner about them: ADR-0001.")

    def test_a_line_same_rule_covers_a_changed_text_and_no_removed_rule(self):
        """id: R-2026-12-31-avh"""
        name = "docs/adr/ADR-0001.md"
        rule = "---\nid: ADR-0001\ntitle: Port\nstatus: {}\n---\n\n## Rule\n\nUse port {}.\n"
        self.start_from({name: rule.format("Accepted", 1)})
        review = f"{REVIEW}\n- same rule: ADR-0001: only the name differs."
        self.commit({name: rule.format("Accepted", "one")}, review=review)
        self.assert_passes()
        self.git("checkout", "-q", "-B", "task", "main")
        self.commit({name: rule.format("Superseded", 1)}, review=review)
        self.assert_waits("ADR-0001 (no longer in force)")

    def test_the_answer_can_name_the_adr_that_supersedes_the_old_one(self):
        """id: R-2026-12-31-avh"""
        rule = "---\nid: {}\ntitle: Port\nstatus: {}\nsupersedes: [{}]\n---\n\n## Rule\n\nUse {}.\n"
        self.start_from(
            {"docs/adr/ADR-0001.md": rule.format("ADR-0001", "Accepted", "", "A")}
        )
        self.commit(
            {
                "docs/adr/ADR-0001.md": rule.format("ADR-0001", "Superseded", "", "A"),
                "docs/adr/ADR-0002.md": rule.format(
                    "ADR-0002", "Accepted", "ADR-0001", "B"
                ),
            },
            plan=f'{PLAN}\n- rule change: ADR-0002: "Use B from now on", 2026-12-31.',
        )
        self.assert_passes()

    def test_a_change_of_what_a_gate_checks_waits(self):
        """id: R-2026-12-28-26e"""
        names = (
            "eslint.config.mjs",
            "ui/.eslintrc.json",
            ".prettierignore",
            ".prettierrc.json",
            "tsconfig.json",
            ".editorconfig",
            "ruff.toml",
            ".coveragerc",
            ".editorconfig-checker.json",
            "vitest.config.ts",
            "config/checkstyle/checkstyle.xml",
        )
        self.start_from({name: "strict\n" for name in names})
        for name in names:
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: "weak\n"})
                self.assert_waits(f"what a gate checks: {name}")

    def test_a_change_of_a_gate_command_waits(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        self.start_from({"Makefile": f"LINT_CMD = eslint . && \\\n  tsc\n{include}"})
        for line in (
            "LINT_CMD = true\n",
            "LINT_CMD = eslint . && \\\n  true\n",
            "LINT_CMD = eslint . && \\\n  tsc\nCONTAINER_GATES = test\n",
            "LINT_CMD = eslint . && \\\n  tsc\noverride TEST_CMD = true\n",
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({"Makefile": line + include})
                self.assert_waits("alters the command of a gate")

    def test_a_change_of_a_gate_command_in_a_define_block_waits(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        block = "define LINT_CMD\n{}\nendef\n" + include
        self.start_from({"Makefile": block.format("eslint .")})
        self.commit({"Makefile": block.format("true")})
        self.assert_waits("alters the command of a gate")

    def test_a_gate_script_or_a_tool_section_waits_and_a_dependency_passes(self):
        """id: R-2026-12-28-26e"""
        package = '{{\n  "scripts": {{\n    "lint": "{}"\n  }},\n  "a": "{}"\n}}\n'
        project = '[project]\ndependencies = ["a=={}"]\n[tool.ruff]\nselect = ["{}"]\n'
        self.start_from(
            {
                "package.json": package.format("eslint .", 1),
                "pyproject.toml": project.format(1, "E"),
            }
        )
        self.commit(
            {
                "package.json": package.format("eslint .", 2),
                "pyproject.toml": project.format(2, "E"),
            }
        )
        self.assert_passes()
        for files in (
            {"package.json": package.format("true", 1)},
            {"pyproject.toml": project.format(1, "")},
        ):
            with self.subTest(files=files):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(files)
                self.assert_waits("alters a gate script")

    def test_a_makefile_change_outside_the_gates_passes(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        self.start_from({"Makefile": f"LINT_CMD = eslint .\n{include}"})
        self.commit(
            {"Makefile": f"LINT_CMD = eslint .\nFORMAT_FIX_CMD = fix\n{include}"}
        )
        self.assert_passes()

    def test_a_shorter_list_of_tests_waits_and_a_longer_one_passes(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        start = "UNIT_TESTS = tests/test_a.py \\\n  tests/test_b.py"
        self.commit({"Makefile": f"{start}\n{include}"})
        self.assert_passes()
        self.start_from({"Makefile": f"{start}\n{include}"})
        self.commit({"Makefile": f"{start} tests/test_c.py\n{include}"})
        self.assert_passes()
        self.git("checkout", "-q", "-B", "task", "main")
        self.commit({"Makefile": f"UNIT_TESTS = tests/test_a.py\n{include}"})
        self.assert_waits("removes an entry from a list of tests")

    def test_a_change_of_the_installed_check_waits(self):
        """id: R-2026-12-28-26e"""
        name = ".claude/skills/r-review/SKILL.md"
        self.commit({name: "changed\n"})
        self.assert_waits(name)

    def test_a_wrong_pathspec_does_not_pass(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        result = self.make("merge-check", "MERGE_HOLD_FILES=:(wrong)x")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("nothing waits", result.stdout)

    def test_a_new_file_that_no_report_names_waits(self):
        """id: R-2026-12-28-26e"""
        self.commit({"src/new.ts": "export const a = 1;\n"})
        self.assert_waits("no coverage report names these new files: src/new.ts")

    def test_the_plan_covers_the_openapi_file_that_the_owner_asked_to_change(self):
        """id: R-2027-01-02-ryy"""
        name = "shared/openapi.json"
        answer = '- api change: {}: "{}", 2027-01-02.'
        for line, passes in (
            (answer.format(name, "Add a route that lists the tags"), True),
            (answer.format(f"`other/openapi.yaml`, `{name}`", "Add it"), True),
            (answer.format(f"[{name}](../../{name})", "Add it"), True),
            (answer.format("other/openapi.yaml", "Add a route"), False),
            (answer.format(name, "<the words of the owner>"), False),
            (answer.format(name, ""), False),
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: "{}\n"}, plan=f"{PLAN}\n{line}")
                if passes:
                    self.assert_passes()
                else:
                    self.assert_waits(f"files that wait: {name}")

    def test_the_line_api_change_covers_no_other_held_file(self):
        """id: R-2027-01-02-ryy"""
        for name in (".github/workflows/openapi.yml", "contract.proto"):
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                line = f'- api change: {name}: "Add a route", 2027-01-02.'
                self.commit({name: "a: 1\n"}, plan=f"{PLAN}\n{line}")
                hold = "MERGE_HOLD_FILES=.github/workflows/ *.proto"
                self.assert_waits(f"files that wait: {name}", hold)

    def test_a_new_file_with_only_types_needs_no_report(self):
        """id: R-2027-01-02-ryy"""
        types = """\
// A comment; run()
/** The user's id. */
/* Another one
   run() */
import type { Row } from "./row";
export type { Row } from "./row";

export interface Tag<T> extends Base {
  name: string; // the name
  list(of: T): Array<{ id: number }>;
}

type Kind = "a;" | 'b' | `c`;
export type Long =
  Partial<Tag<string>>
  | { a: () => void };
type Union =
  | "x"
  | "y";
declare type Map2 = Record<
  string,
  number
>;
"""
        self.commit({"src/types.ts": types, "src/env.d.ts": "declare const A: 1;\n"})
        self.assert_passes()

    def test_a_new_file_with_one_line_that_runs_waits(self):
        """id: R-2027-01-02-ryy"""
        for text in (
            "export type A = 1;\nexport const a = 1;\n",
            "type A = 1; run()\n",
            "interface A {\n  a: 1;\n}\n  run();\n",
            "interface A {\n  a: 1;\n} run();\n",
            "type A = {\n  a: 1;\n}; run();\n",
            "typeCheck();\n",
            "type(1);\n",
            "/* a */ run();\n",
            "/* a\n*/ run();\n",
            "export enum A { B }\n",
            "import { a } from 'b';\n",
            "type A = 1\n  run()\n",
            "/** The user's id. */ export type A = 'a';\nrun();\n",
            "type A = 'b' /* Bob's */ | 'c'\nrun();\n/* end */\n",
            "type A = 1;\n/* open\nrun();\n",
            "type A = `a\n`; run();\n",
        ):
            with self.subTest(text=text):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({"src/new.ts": text})
                self.assert_waits("names these new files: src/new.ts")

    def test_a_new_shell_script_needs_a_test_that_names_it(self):
        """id: R-2027-01-02-ryy"""
        for test, passes in (
            ('def test_run():\n    run("scripts/job.sh")\n', True),
            ("# scripts/job.sh\ndef test_run():\n    pass\n", False),
            ('def test_run():\n    run("scripts/pre-job.sh")\n', False),
            ('def test_run():\n    run("scripts/job.sh.txt")\n', False),
        ):
            with self.subTest(test=test):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({"scripts/job.sh": "echo 1\n", "tests/test_job.py": test})
                if passes:
                    self.assert_passes()
                    (self.project / "build/coverage/kcov").mkdir()
                self.assert_waits("names these new files: scripts/job.sh")
                shutil.rmtree(self.project / "build")

    def test_a_path_without_a_report_passes_and_its_setting_waits(self):
        """id: R-2027-01-02-ryy"""
        self.commit({"tools/new.ts": "run();\n", "src/b.ts": "run();\n"})
        setting = "MERGE_UNMEASURED_FILES=tools/"
        self.assert_waits("names these new files: src/b.ts", setting)
        self.assert_passes(f"{setting} src/*.ts")
        self.git("checkout", "-q", "-B", "task", "main")
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        self.commit({"Makefile": f"MERGE_UNMEASURED_FILES = src/\n{include}"})
        self.assert_waits("alters a setting of merge-check")

    def test_a_new_target_that_the_agent_may_run_waits(self):
        """id: R-2027-01-02-zuj"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        self.commit({"Makefile": f"AGENT_TARGETS = demo-data\n{include}"})
        self.assert_waits("alters a setting of merge-check")

    def test_a_change_of_the_one_test_run_waits(self):
        """id: R-2026-12-28-26e"""
        include = "include .claude/skills/r-github-pipeline/sdlc.mk\n"
        for name in (
            "VITEST_RUN",
            "NODE_TEST_RUN",
            "TEST_RUN",
            "MY_TEST_RUN",
            "COVERED_ONCE",
        ):
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({"Makefile": f"{name} = true\n{include}"})
                self.assert_waits("alters the command of a gate")

    def test_too_few_covered_lines_of_all_reports_wait(self):
        """id: R-2026-12-28-26e"""
        second = "- **Total**: 10 lines\n- **Missing**: 3 lines\n"
        self.commit(coverage=COVERED + second)
        self.assert_waits("tests run 15 of 20 changed lines, less than 80 percent")
        self.assert_passes("MERGE_COVERAGE_MIN=75")

    def test_a_change_without_a_line_to_cover_passes(self):
        """id: R-2026-12-28-26e"""
        self.commit(
            {"src/a.py": BASE_SOURCE + "# A comment.\n"},
            coverage="No lines with coverage information in this diff.\n",
        )
        self.assert_passes()

    def test_a_missing_coverage_report_waits(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        (self.project / "build/coverage/diff.md").unlink()
        self.assert_waits("diff.md is missing")

    def test_a_removed_test_waits(self):
        """id: R-2026-12-28-26e"""
        self.commit({"tests/test_a.py": "def test_one():\n    pass\n"})
        self.assert_waits("removes 1 tests and adds 0")

    def test_a_deleted_test_file_waits_and_a_moved_one_passes(self):
        """id: R-2026-12-28-26e"""
        text = (self.project / "tests/test_b.py").read_text(encoding="utf-8")
        (self.project / "tests/test_b.py").unlink()
        self.commit({"tests/test_c.py": text})
        self.assert_passes()
        self.git("checkout", "-q", "-B", "task", "main")
        (self.project / "tests/test_b.py").unlink()
        self.commit({"tests/test_a.py": "def test_x():\n    return 1\n" * 4})
        self.assert_waits("deletes test files: tests/test_b.py")

    def test_a_skipped_test_waits_in_each_language(self):
        """id: R-2026-12-28-26e"""
        cases = {
            "tests/test_new.py": '@unittest.skip("later")\ndef test_x():\n    pass\n',
            "src/a_test.go": "func TestX(t *testing.T) {\n\tt.Skip()\n}\n",
            "src/a.test.ts": 'it.skip("x", () => {});\n',
            "src/test/java/ATest.java": "@Disabled\n@Test\nvoid x() {}\n",
            "tests/a.bats": '@test "x" {\n  skip\n}\n',
            "tests/test_ä b.py": "def test_x():\n    raise unittest.SkipTest\n",
            "src/b.test.js": "test('x', { skip: true }, () => {});\n",
            "src/c.test.js": "test('x', (t) => {\n  t.skip();\n});\n",
            "src/test/java/BTest.java": "@DisabledOnOs(OS.MAC)\n@Test\nvoid x() {}\n",
            "src/test/java/CTest.java": "@Test\nvoid x() { assumeTrue(false); }\n",
            "src/d.test.js": "test('x', { /* flaky */ skip: true }, () => {});\n",
            "src/e.test.js": "test('x', { skip: flaky }, () => {});\n",
            "src/f.test.js": "test('x', { 'skip': true }, () => {});\n",
            "src/test/groovy/ATest.groovy": "@Test\nvoid x() { run(skip: true) }\n",
            "Tests/ATests/ATests.swift": '@Test(.disabled("later")) func x() {}\n',
            "Tests/ATests/CTests.swift": '@Test(\n  "a",\n  .disabled("later")\n) func x() {}\n',
            "Tests/ATests/ETests.swift": '@Test(\n  "a", .disabled(\n    "later")\n) func x() {}\n',
            "Tests/ATests/DTests.swift": "@Test func x() { withKnownIssue { f() } }\n",
            "App/AppUITests/Login.swift": '@Test(.disabled("later")) func x() {}\n',
            "Tests/ATests/BTests.swift": 'func testX() throws { throw XCTSkip("x") }\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: text})
                self.assert_waits("skip a test")

    def test_a_removed_swift_test_waits_and_a_go_helper_is_no_test(self):
        """id: R-2026-12-28-26e"""
        swift = "Tests/ATests/ATests.swift"
        go = "src/a_test.go"
        tests = {
            swift: "  @MainActor @Test func a() {}\n  @MainActor func testB() {}\n",
            go: "func TestA(t *testing.T) {\n}\n",
        }
        self.start_from(tests)
        for changed, text in (
            (swift, "  @MainActor @Test func a() {}\n"),
            (swift, "  @MainActor func testB() {}\n"),
            (go, "func testServer(t *testing.T) {\n}\n"),
        ):
            with self.subTest(changed=changed, text=text):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({changed: text})
                self.assert_waits("removes 1 tests and adds 0")

    def test_a_line_that_only_looks_like_a_skip_passes(self):
        """id: R-2026-12-28-26e"""
        text = "it('x', () => {\n  commit.only();\n  run({ skip: false });\n});\n"
        self.commit({"src/a.test.ts": text})
        self.assert_passes()

    def test_a_text_with_a_word_for_a_skip_passes(self):
        """id: R-2026-12-28-26e"""
        text = 'it("x", () => {\n  type("todo: x !2026-12-24");\n});\n'
        self.commit({"src/a.test.ts": text})
        self.assert_passes()

    def test_an_open_finding_waits(self):
        """id: R-2026-12-28-26e"""
        for name, text in (
            ("docs/roadmap/W 9.md", "---\nid: W-9\nkind: defect\n---\n"),
            ("docs/requirements/a.md", "| R-1 | A | planned | It waits. |\n"),
        ):
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit({name: text})
                self.assert_waits("the branch adds open work")

    def test_only_a_low_defect_passes(self):
        """id: R-2026-12-28-26e"""
        low = "---\nid: W-8\nkind: defect\nseverity: low\n---\n"
        self.commit({"docs/roadmap/W-8.md": low})
        self.assert_passes()
        for high in (
            "---\nid: W-9\nkind: defect\n---\nseverity: low\n",
            "---\nid: W-9\nkind: defect\nseverity: low\n",
            "id: W-9\nkind: defect\nseverity: low\n---\n",
            low.replace("severity: low", "severity: low\nseverity: high"),
            low.replace("severity: low", "severity: lower"),
            low.replace("\n", "\r\n").replace("low", "high"),
            "\ufeff" + low,
            '---\nid: W-9\nkind: "defect"\n---\n',
        ):
            for name in ("W-7", "W-9"):
                with self.subTest(high=high, name=name):
                    self.git("checkout", "-q", "-B", "task", "main")
                    self.commit(
                        {"docs/roadmap/W-8.md": low, f"docs/roadmap/{name}.md": high}
                    )
                    self.assert_waits("the branch adds open work")

    def test_a_review_without_the_regression_line_waits(self):
        """id: R-2026-12-28-26e"""
        for line in (
            "",
            "- plan: proven: a, by b. regression: none.",
            "- regression:",
            "- [ ] regression: none.",
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(review=f"{PROVEN}\n\n{line}")
                self.assert_waits(
                    "no line 'regression:'. It is a line of its own, as '- regression: none"
                )

    def test_a_regression_line_outside_the_review_section_does_not_count(self):
        """id: R-2026-12-28-26e"""
        self.commit(plan=f"{PLAN}\n- {REGRESSION}", review=PROVEN)
        self.assert_waits("no line 'regression:'")

    def test_the_regression_line_can_stand_in_a_list(self):
        """id: R-2026-12-28-26e"""
        for start in ("- ", "* ", "1. ", "- **", "- `"):
            with self.subTest(start=start):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(review=f"{PROVEN}\n{start}{REGRESSION}")
                self.assert_passes()

    def test_a_review_without_a_line_for_the_plan_waits(self):
        """id: R-2026-12-30-3td"""
        self.commit(review=REGRESSION)
        self.assert_waits("no line 'plan:'")

    def test_a_point_that_is_not_proven_waits(self):
        """id: R-2026-12-30-3td"""
        for line in (
            "- plan: missing: the export has a footer, the owner decides.",
            "- plan: not proven: the export has a footer, no test runs it.",
            "plan: the export has a footer.",
            "* Plan: partly proven: the export has a footer.",
            "  - plan: missing: the export has a footer.",
            "- **plan:** missing: the export has a footer.",
            "1. plan: missing: the export has a footer.",
            "- `plan: missing: the export has a footer.`",
            "- [ ] plan: missing: the export has a footer.",
            "- plan: **proven:**",
        ):
            with self.subTest(line=line):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(review=f"{REVIEW}\n\n{line}")
                self.assert_waits(
                    f"a point of the plan is not proven: {line} (a proven point has"
                )

    def close_first_task(self, line, name="H-2026-12-27-first", plan=PLAN):
        """An earlier history file of the branch, closed with this line."""
        history = f"docs/history/{name}.md"
        self.write(
            history, f"## Plan\n\n{plan}\n\n## Review\n\n{line}\n\n{REGRESSION}\n"
        )
        self.git("add", "--", history)
        self.git("commit", "-q", "-m", "first review")
        self.git("rm", "-q", "--", history)
        self.git("commit", "-q", "-m", "first close")

    def test_a_later_history_file_replaces_the_missing_point_of_an_earlier_one(self):
        """id: R-2026-12-30-3td"""
        for name in ("H-2026-12-27-first", "H-2026-12-28-task"):
            with self.subTest(name=name):
                self.git("checkout", "-q", "-B", "task", "main")
                self.close_first_task("- plan: missing: a header.", name)
                self.commit()
                self.assert_passes()

    def test_a_proven_point_of_an_earlier_history_file_does_not_count(self):
        """id: R-2026-12-30-3td"""
        self.close_first_task(PROVEN)
        self.commit(review=REGRESSION)
        self.assert_waits("no line 'plan:'")

    def test_a_history_file_of_another_task_does_not_count(self):
        """id: R-2026-12-30-3td"""
        old = "docs/history/H-2026-01-01-old.md"
        self.git("checkout", "-q", "main")
        self.write(old, f"## Review\n\n{PROVEN}\n")
        self.git("add", "--", old)
        self.git("commit", "-q", "-m", "old")
        for delete in (False, True):
            with self.subTest(delete=delete):
                self.git("checkout", "-q", "-B", "task", "main")
                self.commit(review=f"{REGRESSION}\n\n- plan: missing: a footer.")
                if delete:
                    self.git("rm", "-q", "--", old)
                else:
                    self.write(old, f"## Review\n\n{PROVEN} Edited.\n")
                    self.git("add", "--", old)
                self.git("commit", "-q", "-m", "clean up")
                self.assert_waits("a point of the plan is not proven")

    def test_a_line_outside_the_review_section_does_not_count(self):
        """id: R-2026-12-30-3td"""
        self.commit(review=f"{REVIEW}\n\n## Notes\n\nPlan: the export has a header.")
        self.assert_passes()

    def test_an_open_history_file_counts(self):
        """id: R-2026-12-30-3td"""
        self.commit()
        self.write(
            "docs/history/H-2026-12-29-next.md",
            f"## Plan\n\n{PLAN}\n\n## Review\n\n- plan: missing: a footer.\n\n{REGRESSION}\n",
        )
        self.git("add", "--", "docs/history")
        self.git("commit", "-q", "-m", "next task")
        self.assert_waits(
            "a point of the plan is not proven: - plan: missing: a footer."
        )

    def start_again(self):
        self.git("checkout", "-q", "-B", "task", "main")

    def test_a_plan_without_the_lines_of_its_size_waits(self):
        """id: R-2026-12-31-ekk"""
        size = "the Plan section has no line 'size:'"
        for plan, reason in (
            ("`r-plan` was not invoked.", size),
            ("- size: medium, because it is so.", size),
            ("- size: [small, normal, or large], because [the reason].", size),
            ("- size: normal, because it is new.", "no line 'boundary:'"),
            ("- size: normal, new.\n- boundary:", "no line 'boundary:'"),
            ("- size: large, new.\n- boundary: a.", "no line 'plan review:'"),
        ):
            with self.subTest(plan=plan):
                self.start_again()
                self.commit(plan=plan)
                self.assert_waits(reason)

    def test_a_plan_with_the_lines_of_its_size_passes(self):
        """id: R-2026-12-31-ekk"""
        for plan in (
            "- size: small, because one line changes.",
            "* **size:** normal, new.\n* **boundary:** [ADR-0001](a.md) holds.",
            "- Size: **Small**, one line.",
            "- size: `small`, one line.",
            "size: large, new.\nboundary: a.\nplan review: nothing found.",
        ):
            with self.subTest(plan=plan):
                self.start_again()
                self.commit(plan=plan)
                self.assert_passes()

    def test_a_line_size_outside_the_plan_section_does_not_count(self):
        """id: R-2026-12-31-ekk"""
        self.commit(plan="None.", review=f"{REVIEW}\n\n- size: small, one line.")
        self.assert_waits("no line 'size:'")

    def test_a_branch_without_a_history_file_waits(self):
        """id: R-2026-12-31-ekk"""
        self.write("src/a.py", "print(1)\n")
        self.git("commit", "-q", "-m", "work", "--", "src/a.py")
        result = self.make("merge-check")
        self.assertIn("the branch has no history file, so no plan", result.stdout)

    def test_a_change_that_outgrew_its_plan_waits(self):
        """id: R-2026-12-31-ekk"""
        small = "- size: small, because one line changes."
        # src/a.py has one removed and one added line of its own.
        for plan, files, passes in (
            (small, {"a.txt": "x\n" * 48, "b.txt": ""}, True),
            (small, {"a.txt": "x\n" * 49}, False),
            (small, {"a.txt": "x\n", "b.txt": "x\n", "c.txt": "x\n"}, False),
            (small, {"docs/a.md": "x\n" * 99}, True),
            (PLAN, {f"{n}.txt": "x\n" for n in range(19)}, True),
            (PLAN, {f"{n}.txt": "x\n" for n in range(20)}, False),
        ):
            with self.subTest(plan=plan, files=len(files), passes=passes):
                self.start_again()
                self.commit(files, plan=plan)
                if passes:
                    self.assert_passes()
                else:
                    self.assert_waits("but the change has")

    def test_only_the_newest_task_of_the_branch_counts_for_its_size(self):
        """id: R-2026-12-31-ekk"""
        small = "- size: small, because one line changes."
        for name in ("H-2026-12-27-first", "H-2026-12-28-task"):
            for lines, passes in ((40, True), (60, False)):
                with self.subTest(name=name, lines=lines):
                    self.start_again()
                    self.write("first.txt", "x\n" * 80)
                    self.git("add", "--", "first.txt")
                    self.git("commit", "-q", "-m", "first work")
                    self.close_first_task(PROVEN, name)
                    self.commit({"a.txt": "x\n" * lines}, plan=small)
                    if passes:
                        self.assert_passes()
                    else:
                        self.assert_waits(f"has 2 files and {lines + 2} lines")

    def test_an_earlier_task_of_the_branch_needs_its_plan_too(self):
        """id: R-2026-12-31-ekk"""
        small = "- size: small, because one line changes."
        for plan, reason in (
            (small, "the plan says small, but the change has 1 files and 80 lines"),
            ("None.", "no line 'size:'"),
        ):
            with self.subTest(plan=plan):
                self.start_again()
                self.write("first.txt", "x\n" * 80)
                self.git("add", "--", "first.txt")
                self.git("commit", "-q", "-m", "first work")
                self.close_first_task(PROVEN, plan=plan)
                self.commit(plan=small)
                self.assert_waits(reason)

    def test_a_moved_file_counts_only_its_changed_lines(self):
        """id: R-2026-12-31-ekk"""
        self.git("checkout", "-q", "main")
        self.write("old.txt", "".join(f"{n}\n" for n in range(300)))
        self.git("add", "--", "old.txt")
        self.git("commit", "-q", "-m", "long file")
        self.start_again()
        self.git("mv", "old.txt", "new.txt")
        self.commit(plan="- size: small, because a file moves.")
        self.assert_passes()

    def test_the_check_and_the_skill_name_the_same_limits(self):
        """id: R-2026-12-31-ekk"""
        skill = (ROOT / "skills/r-plan/SKILL.md").read_text(encoding="utf-8")
        script = ROOT / "skills/r-github-pipeline/scripts/merge-check.sh"
        limits = dict(
            line.split("=")
            for line in script.read_text(encoding="utf-8").splitlines()
            if line.startswith(("small_files=", "small_lines=", "normal_files="))
        )
        for text in (
            f"at most {limits['small_files']} files",
            f"at most {limits['small_lines']} added and removed lines",
            f"more than {limits['normal_files']} files",
        ):
            self.assertIn(text, skill)

    def test_the_merge_needs_the_check_or_the_owner(self):
        """id: R-2026-12-28-26e"""
        self.commit(review="The gates passed.")
        self.assertNotEqual(
            self.make("pull-request-merge", CHECKS=PASSED).returncode, 0
        )
        self.assertFalse(self.merged())
        result = self.make("pull-request-merge", CHECKS=PASSED, OWNER_OK="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged())

    def test_only_the_checked_commit_merges(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        result = self.make("pull-request-merge", CHECKS=PASSED, PULL_HEAD="other")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HEAD is another commit", result.stderr)
        self.assertFalse(self.merged())

    def test_the_owner_does_not_replace_a_failed_check(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        result = self.make("pull-request-merge", CHECKS=FAILED, OWNER_OK="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.merged())

    def test_the_gates_replace_only_a_job_that_billing_stopped(self):
        """id: R-2026-12-28-26e"""
        self.commit()
        billing = {"CHECKS": FAILED, "ANNOTATION": BILLING}
        without = self.make("pull-request-merge", **billing)
        self.assertNotEqual(without.returncode, 0)
        other = self.make(
            "pull-request-merge",
            "MERGE_WITHOUT_CI=1",
            CHECKS=FAILED,
            ANNOTATION=f"{BILLING}\nProcess completed with exit code 2.",
        )
        self.assertNotEqual(other.returncode, 0)
        self.write("build/gates.skipped", "integration\n")
        skipped = self.make("pull-request-merge", "MERGE_WITHOUT_CI=1", **billing)
        self.assertNotEqual(skipped.returncode, 0)
        self.assertFalse(self.merged())
        (self.project / "build/gates.skipped").unlink()
        stamp = (self.project / "build/gates.ok").read_text(encoding="utf-8")
        (self.project / "build/gates.ok").unlink()
        no_gates = self.make(
            "pull-request-merge", "MERGE_WITHOUT_CI=1", OWNER_OK="1", **billing
        )
        self.assertNotEqual(no_gates.returncode, 0)
        self.assertFalse(self.merged())
        self.write("build/gates.ok", stamp)
        result = self.make("pull-request-merge", "MERGE_WITHOUT_CI=1", **billing)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged())
