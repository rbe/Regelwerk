#!/usr/bin/env python3
"""The build of an Apple app: make app-build and its workflow."""

import re
import shutil
import stat
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
SWIFT = ROOT / "skills" / "r-swift"

# Records its arguments, one on each line, as Xcode would get them.
FAKE_XCODEBUILD = """#!/bin/sh
printf '%s\\n' "$@" call-ends >> calls
"""


class AppBuild(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        shutil.copy(SWIFT / "templates" / "Makefile.swift", self.root / "Makefile")
        fake = self.root / "xcodebuild"
        fake.write_text(FAKE_XCODEBUILD, encoding="utf-8")
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)

    def make(self, *args):
        env = support.clean_env(TOOLS="host")
        return support.run_make(self.root, "app-build", "NAME=app", *args, env=env)

    def test_the_app_is_built_for_the_mac_and_the_iphone_without_signing(self):
        """id: R-2027-01-01-b6e"""
        result = self.make("APP_PROJECT=App/Pilot.xcodeproj", "XCODEBUILD=./xcodebuild")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = (self.root / "calls").read_text(encoding="utf-8").split("call-ends\n")
        self.assertEqual(len(calls), 3)
        for call, platform in zip(calls, ("macOS", "iOS Simulator"), strict=False):
            lines = call.splitlines()
            self.assertIn(f"generic/platform={platform}", lines)
            self.assertIn("App/Pilot.xcodeproj", lines)
            self.assertIn("Pilot", lines)
            self.assertIn("CODE_SIGNING_ALLOWED=NO", lines)

    def test_a_package_without_an_app_has_no_host_target(self):
        """id: R-2027-01-01-b6e"""
        self.assertIn("No rule to make target", self.make().stderr)
        text = (SWIFT / "swift.mk").read_text(encoding="utf-8")
        self.assertNotIn("## Host: ", text)

    def test_a_missing_xcode_is_named(self):
        """id: R-2027-01-01-b6e"""
        result = self.make("APP_PROJECT=A.xcodeproj", "XCODEBUILD=no-such-xcode")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("needs a Mac with Xcode", result.stderr)

    def test_the_workflow_only_reads_and_runs_only_app_build(self):
        """id: R-2027-01-01-b6e"""
        text = (SWIFT / "templates" / "apple-app.yml").read_text(encoding="utf-8")
        steps = [line.strip() for line in text.splitlines() if "run: " in line]
        self.assertEqual(steps, ["- run: make app-build"])
        self.assertIn("\npermissions:\n  contents: read\n\n", text)
        self.assertNotIn("secrets.", text)
        self.assertRegex(text, r"(?m)^    runs-on: xcode-\d+$")


class SwiftMakefile(unittest.TestCase):
    def test_the_gates_use_the_formatter_the_compiler_and_swift_test(self):
        """id: R-2027-01-01-44t"""
        text = (SWIFT / "templates" / "Makefile.swift").read_text(encoding="utf-8")
        for variable, tool in (
            ("FORMAT_CMD", "$(SWIFT) format lint --strict"),
            ("LINT_CMD", "-warnings-as-errors"),
            ("TEST_CMD", "$(SWIFT) test"),
        ):
            self.assertRegex(text, rf"(?m)^{variable} = .*{re.escape(tool)}")


if __name__ == "__main__":
    unittest.main()
