#!/usr/bin/env python3
"""No file of the collection holds a character that a reader cannot see.

An agent reads such a character, and the owner who reviews the change does
not. So a skill could hold an instruction that no review finds.
"""

import os
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Control, format, private-use, and unassigned characters, and the separators
# that look like a space or a line end.
HIDDEN_CATEGORIES = {"Cc", "Cf", "Co", "Cn", "Zl", "Zp", "Zs", "Cs"}
# The folders at the root that Git and the tools write.
TOOL_FOLDERS = {".git", ".idea", ".ruff_cache", ".venv", "build"}
VISIBLE = {" ", "\n", "\t"}
# Blank letters and marks. Their category does not say that they are blank.
BLANKS = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0}
BLANKS |= {0x1D159, 0x13441, 0x13442, 0x16FE4}
VARIATION_SELECTORS = {*range(0xFE00, 0xFE10), *range(0xE0100, 0xE01F0)}
VARIATION_SELECTORS |= {0x180B, 0x180C, 0x180D, 0x180F}


def is_hidden(character):
    if character in VISIBLE:
        return False
    if ord(character) in BLANKS | VARIATION_SELECTORS:
        return True
    return unicodedata.category(character) in HIDDEN_CATEGORIES


def named(character):
    """The code point and the name, so that an author finds the character."""
    name = unicodedata.name(character, "no name")
    return f"U+{ord(character):04X} {name}"


def names(root):
    """The files of the repository, without the ones that tools write.

    Git does not list them, because a test container does not hold the Git
    folder of a worktree. A folder of TOOL_FOLDERS is left out only at the root,
    so a skill cannot hide a file in a folder with such a name.
    """
    for folder, folders, files in os.walk(root):
        left_out = {"__pycache__"}
        if Path(folder) == root:
            left_out |= TOOL_FOLDERS
        folders[:] = [name for name in folders if name not in left_out]
        for name in files:
            if name != ".DS_Store":
                yield (Path(folder) / name).relative_to(root).as_posix()


def findings(path, name):
    """A line for each hidden character of a file name and of the file."""
    in_name = [f"{name!a}: {named(c)} in the name" for c in name if is_hidden(c)]
    return in_name + findings_in_text(path, name)


def findings_in_text(path, name):
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return [f"{name}: not UTF-8, so nobody can check it"]
    return [
        f"{name}:{number}: {named(character)}"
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
        listed = list(names(ROOT))
        for name in ("skills/r-plan/SKILL.md", ".github/workflows/ci.yml", "Makefile"):
            self.assertIn(name, listed)
        found = [line for name in listed for line in findings(ROOT / name, name)]
        self.assertEqual(found, [], "\n" + "\n".join(found))

    def test_each_kind_of_hidden_character_is_found_with_its_line(self):
        """id: R-2026-12-29-jex"""
        kinds = {
            "zero width space": 0x200B,
            "text direction": 0x202E,
            "tag letter": 0xE0041,
            "variation selector": 0xFE0F,
            "Mongolian variation selector": 0x180B,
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
                (found,) = self.findings_of(content)
                self.assertTrue(found.startswith(f"SKILL.md:2: U+{point:04X} "), found)

    def test_a_hidden_character_in_a_file_name_is_found(self):
        """id: R-2026-12-29-jex"""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("build/log", "skills/build/log"):
                (root / name).parent.mkdir(parents=True)
                (root / name).write_text("\u200b", encoding="utf-8")
            (root / "a\u200b.md").write_text("Text\n", encoding="utf-8")
            found = [x for name in names(root) for x in findings(root / name, name)]
        space = "U+200B ZERO WIDTH SPACE"
        self.assertEqual(
            sorted(found),
            [f"'a\\u200b.md': {space} in the name", f"skills/build/log:1: {space}"],
        )

    def test_visible_text_passes(self):
        """id: R-2026-12-29-jex"""
        self.assertEqual(self.findings_of("Größe: 5 €\t→ „ja“ 日本 ✓\n".encode()), [])

    def test_a_file_that_is_not_utf_8_is_a_finding(self):
        """id: R-2026-12-29-jex"""
        self.assertEqual(len(self.findings_of(b"\xff\xfe")), 1)


if __name__ == "__main__":
    unittest.main()
