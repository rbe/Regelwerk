#!/usr/bin/env python3
"""No file of the collection holds a character that a reader cannot see.

An agent reads such a character, and the owner who reviews the change does
not. So a skill could hold an instruction that no review finds.
"""

import subprocess
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Control, format, private-use, and unassigned characters, and the separators
# that look like a space or a line end.
HIDDEN_CATEGORIES = {"Cc", "Cf", "Co", "Cn", "Zl", "Zp", "Zs"}
VISIBLE = {" ", "\n", "\t"}
# Blank letters and marks. Their category does not say that they are blank.
BLANKS = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0}
VARIATION_SELECTORS = {*range(0xFE00, 0xFE10), *range(0xE0100, 0xE01F0)}


def is_hidden(character):
    if character in VISIBLE:
        return False
    if ord(character) in BLANKS | VARIATION_SELECTORS:
        return True
    return unicodedata.category(character) in HIDDEN_CATEGORIES


def findings(path, name):
    """A line for each hidden character of a file: name, line, and code point."""
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return [f"{name}: not UTF-8, so nobody can check it"]
    return [
        f"{name}:{number}: U+{ord(character):04X}"
        for number, line in enumerate(text.split("\n"), start=1)
        for character in line
        if is_hidden(character)
    ]


class HiddenCharacters(unittest.TestCase):
    def findings_of(self, content):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SKILL.md"
            path.write_bytes(content)
            return findings(path, "SKILL.md")

    def test_no_file_of_the_collection_holds_a_hidden_character(self):
        """id: R-2026-12-29-jex"""
        listed = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        names = [name for name in listed.split("\0") if (ROOT / name).is_file()]
        self.assertIn("skills/r-plan/SKILL.md", names)
        found = [line for name in names for line in findings(ROOT / name, name)]
        self.assertEqual(found, [], "\n" + "\n".join(found))

    def test_each_kind_of_hidden_character_is_found_with_its_line(self):
        """id: R-2026-12-29-jex"""
        kinds = {
            "zero width space": 0x200B,
            "text direction": 0x202E,
            "tag letter": 0xE0041,
            "variation selector": 0xFE0F,
            "blank letter": 0x3164,
            "private use": 0xE000,
            "no-break space": 0xA0,
            "carriage return": 0x0D,
            "escape": 0x1B,
            "line separator": 0x2028,
        }
        for kind, point in kinds.items():
            with self.subTest(kind):
                content = f"# Title\nText{chr(point)} more\n".encode()
                self.assertEqual(
                    self.findings_of(content), [f"SKILL.md:2: U+{point:04X}"]
                )

    def test_visible_text_passes(self):
        """id: R-2026-12-29-jex"""
        self.assertEqual(self.findings_of("Größe: 5 €\t→ „ja“ 日本 ✓\n".encode()), [])

    def test_a_file_that_is_not_utf_8_is_a_finding(self):
        """id: R-2026-12-29-jex"""
        self.assertEqual(len(self.findings_of(b"\xff\xfe")), 1)


if __name__ == "__main__":
    unittest.main()
