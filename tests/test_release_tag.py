#!/usr/bin/env python3
"""release-tag of tag.mk against a temporary repository and remote."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support


class ReleaseTag(support.CollectionRepository):
    version = "0.24.0"

    def setUp(self):
        super().setUp()
        self.origin = self.root / "origin.git"
        support.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.git("remote", "add", "origin", str(self.origin))
        self.git("tag", "v0.24.0")
        self.git("tag", "v0.9.0", "HEAD")
        self.git("tag", "not-a-version", "HEAD")

    def release_tag(self, *settings):
        return self.make("release-tag", *settings, CI="true")

    def test_a_person_cannot_tag_a_branch_of_this_collection(self):
        """id: R-2026-12-31-2yj"""
        self.git("push", "-q", "-u", "origin", "main")
        self.git("checkout", "-q", "-b", "topic")
        self.write_version("0.25.0")
        self.commit_release("not merged")
        result = self.make("release-tag", CI="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("check out the tip of main", result.stderr)
        self.assertEqual(self.remote_tags(), [])

    def remote_tags(self):
        return self.git("tag", "-l", cwd=self.origin).split()

    def test_a_higher_version_creates_an_annotated_tag_and_pushes_it(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit_release("release 0.25.0")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("v0.25.0", result.stdout)
        self.assertEqual(self.git("cat-file", "-t", "v0.25.0").strip(), "tag")
        self.assertEqual(
            self.git("tag", "-n1", "v0.25.0").split(None, 1)[1].strip(),
            "Release v0.25.0",
        )
        self.assertEqual(
            self.git("rev-parse", "v0.25.0^{commit}").strip(),
            self.git("rev-parse", "HEAD").strip(),
        )
        self.assertIn("v0.25.0", self.remote_tags())

    def test_a_ten_is_higher_than_a_nine(self):
        """id: R-182"""
        self.git("tag", "-d", "v0.24.0")
        self.write_version("0.10.0")
        self.commit_release("release 0.10.0")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("v0.10.0", self.remote_tags())

    def test_the_version_of_the_newest_tag_creates_nothing(self):
        """id: R-182"""
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("exists", result.stdout)
        self.assertEqual(self.remote_tags(), [])

    def test_a_lower_version_creates_nothing_and_says_why(self):
        """id: R-182"""
        self.write_version("0.23.0")
        self.commit_release("older version")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not higher than the newest tag v0.24.0", result.stdout)
        self.assertNotIn("v0.23.0", self.git("tag", "-l").split())
        self.assertEqual(self.remote_tags(), [])

    def test_a_second_run_after_the_tag_creates_nothing_more(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit_release("release 0.25.0")
        self.assertEqual(self.release_tag().returncode, 0)
        again = self.release_tag()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("exists", again.stdout)
        self.assertEqual(self.remote_tags(), ["v0.25.0"])

    def test_an_apm_yml_without_a_version_stops_the_target(self):
        """id: R-182"""
        (self.repo / "apm.yml").write_text("name: ralfskills\n", encoding="utf-8")
        self.commit_release("no version")
        result = self.release_tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no version", result.stderr)


class ProjectTag(unittest.TestCase):
    """A project that includes sdlc.mk, with a clone of its remote."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.origin = self.root / "origin.git"
        self.repo = self.root / "repo"
        support.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        support.git(self.root, "init", "-q", "-b", "main", str(self.repo))
        shutil.copytree(support.ROOT / "skills", self.repo / ".claude" / "skills")
        self.write_makefile("package.json")
        self.git("remote", "add", "origin", str(self.origin))
        self.merge("package.json", self.package("1.2.0"))

    def git(self, *args, cwd=None):
        return support.git(cwd or self.repo, *args, author="owner")

    def write_makefile(self, version_file):
        (self.repo / "Makefile").write_text(
            f"TAG_VERSION_FILE = {version_file}\n"
            "include .claude/skills/r-github-pipeline/sdlc.mk\n",
            encoding="utf-8",
        )

    def package(self, version):
        return (
            '{\n  "name": "app",\n'
            f'  "version": "{version}",\n'
            '  "volta": {\n    "version": "9.9.9"\n  }\n}\n'
        )

    def commit(self, name, text):
        (self.repo / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")

    def merge(self, name, text):
        self.commit(name, text)
        self.git("push", "-q", "-u", "origin", "main")

    def release_tag(self, ci="true"):
        env = support.git_env("owner", TOOLS="host", CI=ci)
        return support.run_make(self.repo, "release-tag", env=env)

    def remote_tags(self):
        return self.git("tag", "-l", cwd=self.origin).split()

    def test_ci_tags_the_merged_version_of_each_file_format(self):
        """id: R-2026-12-31-2yj"""
        files = (
            ("package.json", self.package("1.3.0"), "v1.3.0"),
            ("pyproject.toml", '[project]\nversion = "1.4.0"\n', "v1.4.0"),
            ("apm.yml", "name: app\nversion: 1.5.0\n", "v1.5.0"),
        )
        for name, text, tag in files:
            with self.subTest(file=name):
                self.write_makefile(name)
                self.merge(name, text)
                result = self.release_tag()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(tag, self.remote_tags())
                self.assertEqual(
                    self.git("rev-parse", f"{tag}^{{commit}}"),
                    self.git("rev-parse", "HEAD"),
                )

    def test_a_project_without_a_version_file_gets_no_tag(self):
        """id: R-2026-12-31-2yj"""
        self.write_makefile("")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("the owner tags by hand", result.stdout)
        self.assertEqual(self.remote_tags(), [])

    def test_a_version_that_is_no_release_stops_the_target(self):
        """id: R-2026-12-31-2yj"""
        for version in ("2.0.0-rc.1", "2.0", "02.0.0", "*"):
            with self.subTest(version=version):
                self.commit("package.json", self.package(version))
                result = self.release_tag()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("package.json has no version", result.stderr)
        self.write_makefile("missing.json")
        result = self.release_tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing.json of TAG_VERSION_FILE is missing", result.stderr)
        self.assertEqual(self.remote_tags(), [])

    def test_the_owner_tags_the_tip_of_the_default_branch_without_ci(self):
        """id: R-2026-12-31-2yj"""
        result = self.release_tag(ci="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.remote_tags(), ["v1.2.0"])

    def test_the_owner_cannot_tag_a_commit_that_is_not_merged(self):
        """id: R-2026-12-31-2yj"""
        self.commit("package.json", self.package("1.3.0"))
        result = self.release_tag(ci="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("check out the tip of main before the tag", result.stderr)
        self.assertIn("git remote set-head origin --auto", result.stderr)
        self.assertEqual(self.git("tag", "-l"), "")
        self.assertEqual(self.remote_tags(), [])

    def test_a_tag_that_is_only_on_this_machine_is_named(self):
        """id: R-2026-12-31-2yj"""
        self.git("tag", "v1.2.0")
        result = self.release_tag(ci="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exists only on this machine", result.stderr)
        self.git("push", "-q", "origin", "v1.2.0")
        self.assertEqual(self.release_tag(ci="").returncode, 0)
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        result = self.release_tag(ci="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot read the tags of origin", result.stderr)

    def test_a_failed_push_leaves_no_local_tag(self):
        """id: R-2026-12-31-2yj"""
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        result = self.release_tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("the push of v1.2.0 failed", result.stderr)
        self.assertEqual(self.git("tag", "-l"), "")


if __name__ == "__main__":
    unittest.main()
