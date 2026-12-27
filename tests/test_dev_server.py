#!/usr/bin/env python3
"""The target dev of node.mk, which runs a project from its source."""

import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
PROJECT_MK = ROOT / "skills" / "r-project-setup" / "project.mk"
NODE_MK = ROOT / "skills" / "r-node" / "node.mk"

# Records the arguments and the watch mode of each run. The dev server ends
# with DEV_EXIT.
FAKE_PODMAN = """#!/bin/sh
[ "$1" = run ] || exit 0
echo "$@" >> "$CALL_LOG"
echo "polling=${CHOKIDAR_USEPOLLING:-unset}" >> "$CALL_LOG"
exit "${DEV_EXIT:-0}"
"""

FAKE_NPM = """#!/bin/sh
echo "host npm $*" >> "$CALL_LOG"
"""

FAKE_UNAME = """#!/bin/sh
echo "$HOST_SYSTEM"
"""

SETTINGS = "DEV_SERVER = 1\nDEV_PORT = 8175\n"


class DevServer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name).resolve()
        tools = self.project / "fake-bin"
        path = support.fake_tool(tools, "podman", FAKE_PODMAN)
        support.script(tools / "npm", FAKE_NPM)
        support.script(tools / "uname", FAKE_UNAME)
        self.log = self.project / "calls.log"
        self.env = support.clean_env(
            "TOOLS",
            "CI",
            "NODE_IMAGE",
            "DEPS_REPOS",
            "CHOKIDAR_USEPOLLING",
            PATH=path,
            CALL_LOG=str(self.log),
            HOST_SYSTEM="Linux",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, *args, settings=SETTINGS, **env):
        (self.project / "Makefile").write_text(
            f"{settings}include {PROJECT_MK}\ninclude {NODE_MK}\n", encoding="utf-8"
        )
        return support.run_make(self.project, *args, env={**self.env, **env})

    def dev(self, *args, **options):
        """Runs make dev, which must pass, and returns the recorded lines."""
        result = self.make("dev", *args, **options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return self.log.read_text(encoding="utf-8").splitlines()

    def test_the_project_script_dev_runs_on_one_port_of_the_loopback_address(self):
        """id: R-2026-12-27-ff2 R-115"""
        call, _ = self.dev()
        self.assertIn(" -p 127.0.0.1:8175:8175 ", call)
        self.assertTrue(
            call.endswith(
                "docker.io/library/node:24-bookworm-slim npm run dev -- "
                "--host 0.0.0.0 --port 8175 --strictPort"
            ),
            call,
        )

    def test_a_project_sets_the_command_the_image_and_the_run_arguments(self):
        """id: R-2026-12-27-ff2"""
        settings = SETTINGS + (
            "DEV_CMD = npm run both -- $(DEV_ADDRESS)\n"
            "DEV_IMAGE = $(NODE_DEPS_IMAGE)\n"
            "DEV_RUN_ARGS = -v data:/data\n"
        )
        call, _ = self.dev(settings=settings)
        self.assertIn(" -v data:/data docker.io/library/node:24-bookworm npm", call)
        self.assertTrue(call.endswith("npm run both -- 0.0.0.0"), call)

    def test_the_dependencies_install_first_without_the_port_of_the_server(self):
        """id: R-2026-12-27-ff2 R-2026-12-22-r3u"""
        (self.project / "package-lock.json").write_text("{}\n", encoding="utf-8")
        install, _, server, _ = self.dev()
        self.assertTrue(install.endswith("npm ci"), install)
        self.assertNotIn("8175", install)
        self.assertIn("npm run dev", server)

    def test_host_mode_listens_on_the_loopback_address_only(self):
        """id: R-2026-12-27-ff2"""
        self.assertEqual(
            self.dev("TOOLS=host"),
            ["host npm run dev -- --host 127.0.0.1 --port 8175 --strictPort"],
        )

    def test_the_file_watcher_polls_on_macos_unless_the_owner_turns_it_off(self):
        """id: R-2026-12-27-ff2"""
        self.dev()
        self.dev(HOST_SYSTEM="Darwin")
        lines = self.dev(HOST_SYSTEM="Darwin", CHOKIDAR_USEPOLLING="0")
        self.assertEqual(lines[1::2], ["polling=unset", "polling=1", "polling=0"])
        self.assertIn(" -e CHOKIDAR_USEPOLLING ", lines[0])

    def test_dev_fails_before_the_start_without_a_usable_port(self):
        """id: R-2026-12-27-ff2"""
        for port in ("", "web", "1024"):
            result = self.make("dev", settings=f"DEV_SERVER = 1\nDEV_PORT = {port}\n")
            self.assertNotEqual(result.returncode, 0, port)
            self.assertIn("DEV_PORT", result.stderr)
        self.assertFalse(self.log.exists())

    def test_ctrl_c_ends_dev_without_an_error_and_a_crash_does_not(self):
        """id: R-2026-12-27-ff2"""
        self.dev(DEV_EXIT="130")
        self.assertNotEqual(self.make("dev", DEV_EXIT="1").returncode, 0)

    def test_only_a_project_with_a_dev_server_has_and_lists_the_target(self):
        """id: R-2026-12-27-ff2 R-11"""
        self.assertRegex(self.make("help").stdout, r"(?m)^  dev +Run the project")
        without = self.make("help", settings="")
        self.assertEqual(without.returncode, 0, without.stderr)
        self.assertNotRegex(without.stdout, r"(?m)^  dev ")
        self.assertNotEqual(self.make("dev", settings="").returncode, 0)


if __name__ == "__main__":
    unittest.main()
