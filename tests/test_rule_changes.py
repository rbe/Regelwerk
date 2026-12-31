#!/usr/bin/env python3
"""rule-changes.sh of r-record on a small repository with ADRs and requirement rows."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/r-record/scripts/rule-changes.sh"
HEADER = "| Id | Title | Status | Statement |\n| --- | --- | --- | --- |\n"


def adr(ident, rule, why="It is short.", status="Accepted", supersedes=""):
    return (
        f"---\nid: {ident}\ntitle: Title of {ident}\nstatus: {status}\n"
        f"skills: [r-develop]\nsupersedes: [{supersedes}]\n---\n\n"
        f"# Title of {ident}\n\n## Rule\n\n{rule}\n\n## Why\n\n{why}\n"
    )


def row(ident, statement, status="in force", title="A title"):
    anchor = f'<a id="{ident.lower()}"></a>{ident}'
    return f"| {anchor} | {title} | {status} | {statement} |\n"


class RuleChanges(unittest.TestCase):
    def setUp(self):
        self.project = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.project, ignore_errors=True)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        return support.git(self.project, *args, author="t")

    def commit(self, files):
        for name, text in files.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if text is None:
                path.unlink()
            else:
                path.write_text(text, encoding="utf-8")
        self.git("add", "-A", "--", ".")
        self.git("commit", "-q", "-m", "change")

    def change(self, before, after):
        self.commit({"README.md": "a\n", **before})
        self.base = self.git("rev-parse", "HEAD").strip()
        self.commit({"README.md": "b\n", **after})

    def run_script(self, *args):
        return subprocess.run(
            ["sh", str(SCRIPT), self.base, *args],
            cwd=self.project,
            env=support.git_env(),
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def held(self):
        return [line.split("\t") for line in self.run_script("held").splitlines()]

    def test_a_replaced_sentence_is_listed_with_both_texts_and_held(self):
        """id: R-2026-12-31-avh"""
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", "Listen on 1. Use TLS.")},
            {"docs/adr/ADR-0001.md": adr("ADR-0001", "Listen on 2. Use TLS.")},
        )
        text = self.run_script("list")
        self.assertIn("Changed: <b>ADR-0001</b> <code>Title of ADR-0001</code>", text)
        self.assertIn("```diff\n- Listen on 1.\n+ Listen on 2.\n```", text)
        self.assertNotIn("Use TLS", text)
        self.assertEqual(self.held(), [["text", "ADR-0001", ""]])

    def test_an_added_rule_or_sentence_or_reason_is_listed_and_not_held(self):
        """id: R-2026-12-31-avh"""
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", "Use TLS.")},
            {
                "docs/adr/ADR-0001.md": adr(
                    "ADR-0001", "Use TLS. Log it.", "It is safe."
                ),
                "docs/adr/ADR-0002.md": adr("ADR-0002", "Keep a & b."),
            },
        )
        text = self.run_script("list")
        self.assertIn("- It is short.\n+ Log it.\n+ It is safe.\n", text)
        self.assertIn("Added: <b>ADR-0002</b>", text)
        self.assertIn("+ Keep a & b.\n", text)
        self.assertEqual(self.held(), [])

    def test_links_and_format_and_order_are_no_change(self):
        """id: R-2026-12-31-avh"""
        rows = "docs/requirements/a.md"
        self.change(
            {
                "docs/adr/ADR-0001.md": adr(
                    "ADR-0001", "1. Use ADR-0002.\n2. Read **all** of\n   it."
                ),
                rows: HEADER + row("R-1", "Keep R-2. Then stop."),
            },
            {
                "docs/adr/ADR-0001.md": adr(
                    "ADR-0001",
                    "- Read all of it.\n- Use [ADR-0002](ADR-0002.md).",
                ),
                rows: HEADER + row("R-1", "Then  stop. Keep [R-2](b.md#r-2)."),
            },
        )
        self.assertEqual(self.run_script("list"), "")
        self.assertEqual(self.held(), [])

    def test_a_row_that_moves_to_another_file_is_the_same_rule(self):
        """id: R-2026-12-31-avh"""
        self.change(
            {
                "docs/requirements/a.md": HEADER
                + row("R-1", "Stay.")
                + row("R-2", "Go.")
            },
            {
                "docs/requirements/a.md": HEADER + row("R-1", "Stay."),
                "docs/requirements/b.md": HEADER + row("R-2", "Go."),
            },
        )
        self.assertEqual(self.run_script("list"), "")
        self.assertEqual(self.held(), [])

    def test_a_removed_rule_in_force_is_held_and_a_planned_row_is_not(self):
        """id: R-2026-12-31-avh"""
        name = "docs/requirements/a.md"
        self.change(
            {
                name: HEADER
                + row("R-1", "Stay a \\| b.")
                + row("R-2", "Later.", "planned")
            },
            {name: HEADER + row("R-3", "New.")},
        )
        text = self.run_script("list")
        self.assertIn("Removed: <b>R-1</b>", text)
        self.assertIn("- Stay a | b.\n", text)
        self.assertIn("Removed: <b>R-2</b>", text)
        self.assertIn("Added: <b>R-3</b>", text)
        self.assertEqual(self.held(), [["gone", "R-1", ""]])

    def test_a_superseded_adr_is_held_with_the_id_of_its_successor(self):
        """id: R-2026-12-31-avh"""
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", "Use A.")},
            {
                "docs/adr/ADR-0001.md": adr("ADR-0001", "Use A.", status="Superseded"),
                "docs/adr/ADR-0002.md": adr(
                    "ADR-0002", "Use B.", supersedes="ADR-0001"
                ),
            },
        )
        self.assertIn(
            "Changed from <code>Accepted</code> to <code>Superseded</code>: <b>ADR-0001</b>",
            self.run_script("list"),
        )
        self.assertEqual(self.held(), [["gone", "ADR-0001", "ADR-0002 "]])

    def test_a_changed_line_of_a_code_block_is_held(self):
        """id: R-2026-12-31-avh"""
        block = "Set this:\n\n```yaml\nport: {}\n# a comment\n```"
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", block.format(1))},
            {"docs/adr/ADR-0001.md": adr("ADR-0001", block.format(2))},
        )
        self.assertIn("- port: 1\n+ port: 2\n", self.run_script("list"))
        self.assertEqual(self.held(), [["text", "ADR-0001", ""]])

    def test_a_sentence_that_moves_to_another_section_or_list_is_held(self):
        """id: R-2026-12-31-avh"""
        text = "### Goals\n\n- Search.\n- Sort.\n\n### Non-goals\n\n{}- Sync.\n\nNever:\n\n- Print.\n"
        lists = "Allowed:\n\n- A.\n{}\nForbidden:\n\n- C.\n{}"
        bold = "**Allowed**\n\n- A.\n{}\n**Forbidden:**\n\n- C.\n{}"
        nested = "- Allowed:\n  - A.\n{}- Forbidden:\n  - C.\n{}"
        for before, after, shown in (
            (
                text.format(""),
                text.format("- Search.\n").replace("Goals\n\n- Search.\n", "Goals\n\n"),
                "- [Rule / Goals] Search.\n+ [Rule / Non-goals] Search.\n",
            ),
            (
                lists.format("- B.\n", ""),
                lists.format("", "- B.\n"),
                "- [Rule / Allowed:] B.\n+ [Rule / Forbidden:] B.\n",
            ),
            (
                bold.format("- B.\n", ""),
                bold.format("", "- B.\n"),
                "- [Rule / **Allowed**] B.\n+ [Rule / **Forbidden:**] B.\n",
            ),
            (
                nested.format("  - B.\n", ""),
                nested.format("", "  - B.\n"),
                "- [Rule / Allowed:] B.\n+ [Rule / Forbidden:] B.\n",
            ),
        ):
            with self.subTest(shown=shown):
                self.change(
                    {"docs/adr/ADR-0001.md": adr("ADR-0001", before)},
                    {"docs/adr/ADR-0001.md": adr("ADR-0001", after)},
                )
                self.assertIn(shown, self.run_script("list"))
                self.assertEqual(self.held(), [["text", "ADR-0001", ""]])

    def test_a_new_title_or_a_name_in_a_code_span_is_held(self):
        """id: R-2026-12-31-avh"""
        start = adr("ADR-0001", "Read `src/**` and `a_b`.")
        for after in (
            start.replace("title: Title", "title: No title"),
            start.replace("a_b", "ab"),
            start.replace("src/**", "src/*"),
            start.replace("src/**", "src/"),
        ):
            with self.subTest(after=after):
                self.change(
                    {"docs/adr/ADR-0001.md": start}, {"docs/adr/ADR-0001.md": after}
                )
                self.assertIn("Changed: <b>ADR-0001</b>", self.run_script("list"))
                self.assertEqual(self.held(), [["text", "ADR-0001", ""]])

    def test_an_added_sentence_or_comment_or_mark_near_a_rule_is_not_held(self):
        """id: R-2026-12-31-avh"""
        start = "Never:\n\n- Print *all*\n  of it.\n"
        for after in (
            start.replace("Never:", "This holds in tests. **Never:**"),
            start.replace("*all*", "_all_"),
            start.replace("*all*\n", "all\n<!-- a note -->\n"),
        ):
            with self.subTest(after=after):
                self.change(
                    {"docs/adr/ADR-0001.md": adr("ADR-0001", start)},
                    {"docs/adr/ADR-0001.md": adr("ADR-0001", after)},
                )
                self.assertEqual(self.held(), [])

    def test_a_comment_mark_in_a_code_span_hides_no_later_rule(self):
        """id: R-2026-12-31-avh"""
        rule = 'Run `grep "<!--"`.\n\nUse {}.'
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", rule.format("TLS"))},
            {"docs/adr/ADR-0001.md": adr("ADR-0001", rule.format("nothing"))},
        )
        self.assertEqual(self.held(), [["text", "ADR-0001", ""]])

    def test_a_rule_in_a_comment_or_in_a_subfolder_is_gone(self):
        """id: R-2026-12-31-avh"""
        rows = "docs/requirements/a.md"
        self.change(
            {
                "docs/adr/ADR-0001.md": adr("ADR-0001", "Use TLS.\n\nLog it."),
                "docs/adr/ADR-0002.md": adr("ADR-0002", "Write `<!--` in it."),
                rows: HEADER + row("R-1", "Stay."),
            },
            {
                "docs/adr/ADR-0001.md": adr(
                    "ADR-0001", "Log it.\n\n<!--\n\nUse TLS.\n\n-->"
                ),
                "docs/adr/ADR-0002.md": None,
                "docs/adr/old/ADR-0002.md": adr("ADR-0002", "Write `<!--` in it."),
                rows: HEADER + "<!-- " + row("R-1", "Stay.") + "-->\n",
            },
        )
        self.assertIn("- Write `<!--` in it.\n", self.run_script("list"))
        self.assertEqual(
            self.held(),
            [["text", "ADR-0001", ""], ["gone", "ADR-0002", ""], ["gone", "R-1", ""]],
        )

    def test_a_rejected_alternative_is_a_reason(self):
        """id: R-2026-12-31-avh"""
        rule = "Use A.\n\n## Alternatives considered\n\n{}"
        self.change(
            {"docs/adr/ADR-0001.md": adr("ADR-0001", rule.format("B is slow."))},
            {"docs/adr/ADR-0001.md": adr("ADR-0001", rule.format("B is big."))},
        )
        self.assertIn("- B is slow.\n+ B is big.\n", self.run_script("list"))
        self.assertEqual(self.held(), [])

    def test_the_list_escapes_html_in_the_title_and_the_status(self):
        """id: R-2026-12-31-avh"""
        name = "docs/requirements/a.md"
        self.change(
            {name: HEADER + row("R-1", "Stay.")},
            {name: HEADER + row("R-1", "Stay.", "a & <!- b", "The <b> title")},
        )
        text = self.run_script("list")
        self.assertIn("to <code>a &amp; &lt;!- b</code>:", text)
        self.assertIn("<code>The &lt;b&gt; title</code>", text)

    def test_a_long_list_fits_into_the_description_and_a_second_run_keeps_it(self):
        """id: R-2026-12-31-avh"""
        rows = [row(f"R-{number}", "Long " * 200) for number in range(400)]
        self.change({}, {"docs/requirements/a.md": HEADER + "".join(rows)})
        body = self.project / "body.md"
        body.write_text("Intro.\n" + "a line\n" * 4000, encoding="utf-8")
        first = self.run_script("body", "body.md")
        self.assertLess(len(first), 65536)
        self.assertTrue("+ Long Long" in first)
        self.assertTrue("The text is too long for this list." in first)
        self.assertRegex(first[-15000:], r"And \d+ more rules\.")
        body.write_text(first, encoding="utf-8")
        self.assertEqual(self.run_script("body", "body.md"), first)
        self.assertEqual(self.run_script("list").count("+ Long Long"), 400)

    def test_a_lost_end_marker_deletes_no_text_of_the_description(self):
        """id: R-2026-12-31-avh"""
        self.change({}, {"docs/adr/ADR-0001.md": adr("ADR-0001", "Use TLS.")})
        body = self.project / "body.md"
        body.write_text(
            "<!-- rule-changes: start -->\nA note.\n<!-- history: H-1 a -->\nText.\n",
            encoding="utf-8",
        )
        first = self.run_script("body", "body.md")
        body.write_text(first, encoding="utf-8")
        second = self.run_script("body", "body.md")
        self.assertEqual(second, first)
        for part in ("A note.\n", "Text.\n", "+ Use TLS.\n"):
            self.assertEqual(second.count(part), 1)

    def test_the_list_takes_its_place_in_the_description_once(self):
        """id: R-2026-12-31-avh"""
        self.change({}, {"docs/adr/ADR-0001.md": adr("ADR-0001", "Use <a>.")})
        body = self.project / "body.md"
        body.write_text("Intro.\n\n<!-- history: H-1 a -->\nText.\n", encoding="utf-8")
        first = self.run_script("body", "body.md")
        self.assertLess(first.index("Intro."), first.index("## Changed rules"))
        self.assertLess(first.index("## Changed rules"), first.index("<!-- history:"))
        body.write_text(first, encoding="utf-8")
        self.assertEqual(self.run_script("body", "body.md"), first)
        body.write_text(first.replace("\n", "\r\n"), encoding="utf-8")
        self.assertEqual(self.run_script("body", "body.md").count("## Changed"), 1)
        self.commit({"docs/adr/ADR-0001.md": None})
        body.write_text(first, encoding="utf-8")
        self.assertNotIn("Changed rules", self.run_script("body", "body.md"))


if __name__ == "__main__":
    unittest.main()
