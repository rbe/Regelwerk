#!/usr/bin/env python3
"""The guard hooks: each script refuses its command and lets the rest pass."""

import json
import subprocess
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "hooks"
SCRIPTS = HOOKS / "scripts"


def run_hook(script, hook_input):
    """Run one hook script with the hook input on stdin."""
    return subprocess.run(
        ["sh", str(SCRIPTS / script)],
        input=hook_input,
        capture_output=True,
        text=True,
        check=False,
    )


def bash_input(command):
    """The PreToolUse input of the Bash tool for one command."""
    return json.dumps(
        {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command, "description": "a step"},
        }
    )


class GuardTest(unittest.TestCase):
    script = ""

    def decision(self, command):
        result = run_hook(self.script, bash_input(command))
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout.strip():
            return "allow"
        return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]

    def assert_denied(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.decision(command), "deny")

    def assert_allowed(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.decision(command), "allow")


class BareGitAddTest(GuardTest):
    script = "block-bare-git-add.sh"

    def test_a_command_that_stages_the_whole_working_copy_is_refused(self):
        """id: R-124"""
        self.assert_denied(
            "git add -A",
            "git add .",
            "git add --all",
            "git add -u",
            "git add :/",
            "git add -A .",
            "sudo git add -A",
            "git -C repo add .",
            "cd repo && git add -A && git commit -m 'x'",
            "echo start\ngit add .",
            'git commit -am "fix"',
            "git commit -a -m fix",
            "git commit --all",
        )

    def test_a_command_that_names_its_files_passes(self):
        """id: R-124"""
        self.assert_allowed(
            "git add src/ tests/",
            "git add -A src/ tests/",
            "git add -u docs/",
            "git add README.md",
            'git commit -m "add -A to the docs"',
            "git commit --amend --no-edit",
            "git status",
            "ls -a",
        )

    def test_the_refusal_names_the_staging_rule(self):
        """id: R-124"""
        result = run_hook(self.script, bash_input("git add -A"))
        reason = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertIn("R-114", reason["permissionDecisionReason"])


class PythonFileWriteTest(GuardTest):
    script = "block-python-file-write.sh"

    def test_an_inline_python_script_that_writes_a_project_file_is_refused(self):
        """id: R-124"""
        self.assert_denied(
            'python3 - <<EOF\nfrom pathlib import Path\np = Path("src/app.py")\n'
            'p.write_text(p.read_text().replace("a", "b"))\nEOF',
            "python -c \"open('docs/x.md', 'w').write('x')\"",
            "uv run python -c \"open('./tests/t.py', 'a').write('x')\"",
            "make py ARGS=\"-c \\\"open('skills/r-x/SKILL.md', 'w').write('x')\\\"\"",
        )

    def test_a_reading_script_and_a_script_that_writes_build_output_pass(self):
        """id: R-124"""
        self.assert_allowed(
            "python3 -c \"print(open('src/app.py').read())\"",
            "python3 -c \"import sys; sys.stdout.write(open('src/app.py').read())\"",
            "python3 -c \"open('build/report.txt', 'w').write('x')\"",
            "python3 -c \"open('/tmp/x.txt', 'w').write('x')\"",
            "sed -n 1,5p src/app.py",
            "echo write_text src/app.py",
        )


class HookBypassTest(GuardTest):
    script = "block-hook-bypass.sh"

    def test_a_command_that_skips_the_git_hooks_is_refused(self):
        """id: R-127"""
        self.assert_denied(
            "git push --no-verify",
            "git push -u origin topic --no-verify",
            "cd repo && git commit -m fix --no-verify",
            "git -C repo push --no-verify origin main",
            "git -c core.hooksPath=/dev/null push",
            "sudo git push --no-verify",
        )

    def test_another_way_to_write_the_bypass_is_refused(self):
        """id: R-127"""
        self.assert_denied(
            'bash -c "git push --no-verify"',
            "sh -ec 'cd repo; git push --no-verify'",
            "eval 'git push --no-verify'",
            "GIT_TRACE=1 git push --no-verify",
            "env A=1 git push --no-verify",
            "sudo -u me env A=1 /usr/bin/git push --no-verify",
            "timeout 60 git push --no-verify",
            'git push "--no-verify"',
            "git push --no-ver\\ify",
            "git push --no-verif",
            "git --no-pager push --no-verify",
            "git push 2>&1 --no-verify",
            "git push \\\n  --no-verify",
            "if true; then git push --no-verify; fi",
            "(git push --no-verify)",
            'result="$(git push --no-verify)"',
            "result=`git push --no-verify`",
            "bash <<'EOF'\ngit push --no-verify\nEOF",
            "cat <<'EOF' > note\nit's\nEOF\ngit push --no-verify",
            "echo $((1 << 2))\ngit push --no-verify",
            "(( x = 1 << 2 ))\ngit push --no-verify",
            "grep x <<< 'a b'; git push --no-verify",
            'bash <<< "git push --no-verify"',
            'bash -c "cd repo\ngit push --no-verify"',
            "eval 'cd repo\ngit push --no-verify'",
            "git commit -m $'Don\\'t' && git push --no-verify",
            "bash -c $'git push --no-verify'",
            "cat <<'EOF' | bash\ngit push --no-verify\nEOF",
            'echo "git push --no-verify" | sh',
            "2>/dev/null git push --no-verify",
            "2> /dev/null git push --no-verify",
            "find . -maxdepth 0 -exec git push --no-verify ';'",
            'git commit -m "Title\n--\nbody" --no-verify',
            "git commit -n -m fix",
            "git commit -in -m fix file",
            "git commit -anm fix",
        )

    def test_a_setting_that_moves_the_git_hooks_is_refused(self):
        """id: R-127"""
        self.assert_denied(
            "git -c CORE.HOOKSPATH=/dev/null push",
            "git --config-env=core.hooksPath=EMPTY push",
            "git config core.hooksPath /dev/null",
            "git config --global core.hooksPath /dev/null && git push",
            "git config set core.hooksPath /dev/null",
            "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath"
            " GIT_CONFIG_VALUE_0=/dev/null git push",
            "env GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath git push",
            "export GIT_CONFIG_KEY_0=core.hooksPath",
        )

    def test_a_text_that_only_names_the_bypass_passes(self):
        """id: R-127"""
        self.assert_allowed(
            'git commit -m "Refuse git push --no-verify"',
            "git commit -m 'Say why; git push --no-verify is refused'",
            "git commit -am --no-verify",
            "git commit -mn",
            'git commit -m "Title\n\n-n skips the hooks\n--no-verify\n"',
            'grep -rn "GIT_CONFIG_KEY_0=core.hooksPath" .',
            "git config core.hooksPath 2> /dev/null",
            "echo 'git push --no-verify' | grep push",
            "git commit -m \"$(cat <<'EOF'\nDon't (ever) write:\n"
            'git push --no-verify "now"\nEOF\n)"',
            "cat > note.md <<'EOF'\ngit push --no-verify\nEOF",
            'grep -rn "git push --no-verify" docs',
            "grep -rn core.hooksPath docs",
            "git log --grep=--no-verify",
            "git push origin topic # not --no-verify",
            "git config --get core.hooksPath",
            "git config core.hooksPath",
            "git config --unset core.hooksPath",
        )

    def test_a_push_and_a_commit_with_the_hooks_pass(self):
        """id: R-127"""
        self.assert_allowed(
            "git push -u origin topic",
            "git push -n origin topic",
            "git commit -m fix",
            "git -c user.name=x commit -m fix",
            "echo git push --no-verify",
        )

    def test_the_refusal_names_the_gate_rule(self):
        """id: R-127"""
        result = run_hook(self.script, bash_input("git push --no-verify"))
        reason = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertIn("R-127", reason["permissionDecisionReason"])


class DestructiveGitTest(GuardTest):
    script = "block-destructive-git.sh"

    def test_a_reset_that_deletes_changes_is_refused(self):
        """id: R-124"""
        self.assert_denied(
            "git reset --hard",
            "git reset -q --hard origin/main",
            "git reset --har HEAD~1",
            "git fetch && git -C repo reset --hard FETCH_HEAD",
            'sh -c "git reset --hard"',
            "bash -c -x -- 'git reset --hard'",
            "git submodule foreach git reset --hard",
            "git submodule --quiet foreach --recursive 'git reset --hard'",
            "git --attr-source HEAD reset --hard",
            "flock build/lock git reset --hard",
        )

    def test_a_clean_that_deletes_files_is_refused(self):
        """id: R-124"""
        self.assert_denied(
            "git clean -f",
            "git clean -xfd",
            "git clean -d --force",
            "git clean -e keep.txt -f",
            "git -c clean.requireForce=false clean -d",
        )

    def test_a_forced_push_is_refused(self):
        """id: R-124"""
        self.assert_denied(
            "git push --force",
            "git push -uf origin topic",
            "git push origin +topic",
            "git push --mirror backup",
            "git push --force-with-lease --force origin topic",
        )

    def test_a_command_that_keeps_the_work_passes(self):
        """id: R-124"""
        self.assert_allowed(
            "git reset --keep origin/main",
            "git reset HEAD src/app.py",
            "git reset --soft HEAD~1",
            "git clean -n",
            "git clean -fdn",
            "git clean -n -e -f",
            "git submodule foreach git status",
            "git submodule update --init",
            "git push origin topic",
            "git push --follow-tags origin topic",
            "git push --force-with-lease origin topic",
            "git push --force --dry-run origin topic",
            "git push -o +x origin topic",
            "git fetch --force origin main",
            "git branch -f topic main",
        )

    def test_a_text_that_only_names_the_command_passes(self):
        """id: R-124"""
        self.assert_allowed(
            'git commit -m "Refuse git reset --hard"',
            "grep -rn 'git push --force' docs",
            "cat > note.md <<'EOF'\ngit clean -f\nEOF",
        )

    def test_the_refusal_names_a_command_that_keeps_the_work(self):
        """id: R-124"""
        result = run_hook(self.script, bash_input("git reset --hard"))
        answer = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertIn("git reset --keep", answer["permissionDecisionReason"])


class HookInputTest(unittest.TestCase):
    def test_a_hook_input_without_a_command_blocks_with_a_message(self):
        """id: R-124"""
        for script in (
            "block-bare-git-add.sh",
            "block-python-file-write.sh",
            "block-hook-bypass.sh",
            "block-destructive-git.sh",
        ):
            with self.subTest(script=script):
                result = run_hook(script, '{"tool_input": {"cmd": "ls"}}')
                self.assertEqual(result.returncode, 2)
                self.assertIn("tool_input.command", result.stderr)

    def test_a_command_in_the_description_does_not_count(self):
        """id: R-124"""
        hook_input = json.dumps(
            {"tool_input": {"description": "git add -A", "command": "ls"}}
        )
        result = run_hook("block-bare-git-add.sh", hook_input)
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_the_hook_file_runs_each_script_before_each_bash_command(self):
        """id: R-124"""
        hooks = json.loads((HOOKS / "r-guards.json").read_text(encoding="utf-8"))
        (group,) = hooks["hooks"]["PreToolUse"]
        self.assertEqual(group["matcher"], "Bash")
        commands = [hook["command"] for hook in group["hooks"]]
        for script in (
            "block-bare-git-add.sh",
            "block-python-file-write.sh",
            "block-hook-bypass.sh",
            "block-destructive-git.sh",
        ):
            self.assertIn(
                f'sh "${{CLAUDE_PLUGIN_ROOT}}/hooks/scripts/{script}"', commands
            )


if __name__ == "__main__":
    unittest.main()
