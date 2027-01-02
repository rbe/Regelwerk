#!/usr/bin/env python3
"""The workflow templates of r-github-pipeline: jobs, blocks, and pinned actions."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "skills" / "r-github-pipeline" / "templates" / "ci.yml"
COLLECTION_CI = ROOT / ".github" / "workflows" / "ci.yml"
WORKFLOWS = [*TEMPLATE.parent.glob("*.yml"), *COLLECTION_CI.parent.glob("*.yml")]


def actions(text):
    """The text after each `uses:` of a workflow."""
    return re.findall(r"(?m)^[ -]*uses:[ ]*(.*)$", text)


def jobs(text):
    """Return the text of each job under `jobs:` by its id."""
    body = text[text.index("\njobs:\n") :]
    found = {}
    for match in re.finditer(r"(?ms)^  ([a-z-]+):\n(.*?)(?=^  [a-z-]+:\n|\Z)", body):
        found[match.group(1)] = match.group(2)
    return found


def if_line(job):
    match = re.search(r"(?m)^    if: (>-\n(?:      .*\n)+|[^\n]*\n)", job)
    return match.group(1) if match else ""


class WorkflowTemplate(unittest.TestCase):
    def setUp(self):
        self.text = TEMPLATE.read_text(encoding="utf-8")
        self.jobs = jobs(self.text)

    def test_the_template_runs_on_a_schedule_and_offers_the_job_skills_update(self):
        """id: R-175"""
        self.assertRegex(self.text, r'(?m)^  schedule:\n    - cron: "17 5 \* \* \*"\n')
        options = self.text[
            self.text.index("        options:") : self.text.index("\nconcurrency:")
        ]
        self.assertIn("          - skills-update\n", options)

    def test_the_update_job_runs_the_target_with_the_permissions_it_needs(self):
        """id: R-175"""
        job = self.jobs["skills-update"]
        self.assertIn(
            "if: github.event_name == 'schedule' || inputs.job == 'skills-update'", job
        )
        for permission in (
            "contents: write",
            "pull-requests: write",
            "actions: write",
        ):
            self.assertIn(f"      {permission}\n", job)
        self.assertRegex(
            job,
            r"      - uses: actions/checkout@.+\n        with:\n          fetch-depth: 0\n",
        )
        self.assertIn("      - run: make skills-update-ci\n", job)
        self.assertNotIn("needs:", job)

    def test_the_update_job_hands_the_optional_skills_token_to_checkout_and_make(self):
        """id: R-183"""
        job = self.jobs["skills-update"]
        self.assertIn("token: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("GH_TOKEN: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("SKILLS_TOKEN_SET: ${{ secrets.SKILLS_TOKEN != '' }}", job)

    def test_the_merge_job_runs_after_report_on_an_update_branch_only(self):
        """id: R-2026-12-14-2n9"""
        job = self.jobs["skills-merge"]
        # The merge job needs every job of the pipeline, for JOB_RESULTS.
        needs = re.findall(r"(?m)^      - ([a-z-]+)$", job)
        self.assertEqual(set(needs), set(self.jobs) - {"skills-update", "skills-merge"})
        condition = " ".join(if_line(job).replace(">-", "").split())
        self.assertTrue(condition.startswith("!cancelled() && "), condition)
        # A makefile of v0.52.0 or older opens the branch ralfskills-vX.Y.Z.
        self.assertIn(
            "&& (startsWith(github.ref_name, 'regelwerk-v')"
            " || startsWith(github.ref_name, 'ralfskills-v')) &&",
            condition,
        )
        self.assertIn("needs.report.result == 'success'", condition)
        self.assertIn(
            "(github.event_name == 'push' || inputs.job == 'report')", condition
        )
        for permission in (
            "contents: write",
            "pull-requests: write",
            "actions: write",
        ):
            self.assertIn(f"      {permission}\n", job)
        self.assertIn("      - run: make skills-merge-ci\n", job)
        self.assertIn("JOB_RESULTS: ${{ join(needs.*.result, ' ') }}", job)
        self.assertIn("GH_TOKEN: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("SKILLS_AUTO_MERGE: ${{ vars.SKILLS_AUTO_MERGE }}", job)

    def test_the_other_jobs_do_not_run_on_the_schedule_or_for_the_update_job(self):
        """id: R-175"""
        guard = "github.event_name != 'schedule' && inputs.job != 'skills-update'"
        self.assertIn(guard, if_line(self.jobs["setup"]))
        report = if_line(self.jobs["report"])
        self.assertIn("!cancelled()", report)
        self.assertIn(guard, report)
        self.assertNotIn("skills-update", self.jobs["report"].split("    if:")[0])
        for name in ("build", "test", "docs", "publish-container"):
            job = self.jobs[name]
            self.assertRegex(job, r"(?m)^    needs: ", name)
            condition = if_line(job)
            self.assertNotIn("schedule", condition, name)
            self.assertNotIn("always()", condition, name)
            self.assertNotIn("!cancelled()", condition, name)
        # A job after setup runs only on a push or for a named job.
        for name in ("build", "test", "docs"):
            self.assertIn("github.event_name == 'push'", if_line(self.jobs[name]))

    def test_build_uploads_dist_only_for_a_run_that_publishes(self):
        """id: R-94"""
        publish = " ".join(
            if_line(self.jobs["publish-container"]).replace(">-", "").split()
        )
        steps = re.split(r"(?m)^      - ", self.jobs["build"])
        dist = [step for step in steps if "          name: dist\n" in step]
        self.assertEqual(len(dist), 1)
        self.assertIn(
            f"if: >- ({publish}) && hashFiles('build/dist/**') != '' with:",
            " ".join(dist[0].split()),
        )
        self.assertNotIn("build/image", self.text)

    def test_publish_takes_dist_when_the_build_uploaded_it(self):
        """id: R-126"""
        job = " ".join(self.jobs["publish-container"].split())
        self.assertRegex(
            job,
            r"download-artifact@\S+ # \S+ with: pattern: dist merge-multiple: true path: build/dist",
        )

    def test_the_template_has_no_github_release_job(self):
        """id: R-202"""
        self.assertNotIn("publish-github", self.text)
        self.assertNotIn("publish-github", self.jobs)
        self.assertNotIn("gh release", self.text)

    def test_the_concurrency_group_keeps_the_scheduled_run_apart_from_a_push_run(self):
        """id: R-175"""
        group = re.search(r"(?m)^  group: (.*)$", self.text).group(1)
        self.assertIn("github.event_name == 'schedule'", group)
        self.assertIn("inputs.job == 'skills-update'", group)
        self.assertIn("github.ref", group)

    def test_the_template_is_one_file_for_every_project(self):
        """id: R-196"""
        self.assertNotIn(": keep", self.text)
        self.assertNotIn("OWNER", self.text)
        self.assertNotIn("NODE_VERSION", self.text)

    def test_the_docs_job_runs_only_when_the_project_renders_docs(self):
        """id: R-176"""
        job = self.jobs["docs"]
        self.assertIn("    needs: setup\n", job)
        self.assertIn("needs.setup.outputs.docs == 'true' &&", if_line(job))
        self.assertIn("docs: ${{ steps.scope.outputs.docs }}\n", self.jobs["setup"])
        self.assertIn("      - run: make docs\n", job)
        self.assertIn("path: build/docs\n", job)
        self.assertIn("name: report-docs\n", job)
        self.assertIn('contains(fromJSON(\'["docs","report"]\'), inputs.job)', job)
        self.assertEqual(len(re.findall(r"retention-days: (\d+)", job)), 2)
        self.assertIn("retention-days: 14\n", job)

    def test_the_report_gets_the_result_of_every_job(self):
        """id: R-196"""
        job = self.jobs["report"]
        self.assertIn("          NEEDS: ${{ toJSON(needs) }}\n", job)
        self.assertEqual(
            set(re.findall(r"(?m)^      - ([a-z-]+)$", job)),
            {"setup", "build", "test", "docs", "publish-container", "release-tag"},
        )

    def test_the_tag_job_runs_only_after_a_passed_push_to_the_default_branch(self):
        """id: R-2026-12-31-2yj"""
        job = self.jobs["release-tag"]
        self.assertEqual(
            re.findall(r"(?m)^      - ([a-z-]+)$", job),
            ["setup", "build", "test", "docs"],
        )
        condition = " ".join(if_line(job).replace(">-", "").split())
        self.assertEqual(
            condition.split(" && "),
            [
                "!cancelled()",
                "needs.setup.outputs.release-tag == 'true'",
                "!contains(needs.*.result, 'failure')",
                "!contains(needs.*.result, 'cancelled')",
                "github.event_name == 'push'",
                "github.ref == format('refs/heads/{0}', "
                "github.event.repository.default_branch)",
            ],
        )
        self.assertIn(
            "release-tag: ${{ steps.scope.outputs.release-tag }}\n", self.jobs["setup"]
        )
        self.assertIn("    permissions:\n      contents: write\n    steps:\n", job)
        self.assertIn("          fetch-depth: 0\n          fetch-tags: true\n", job)
        self.assertEqual(re.findall(r"run: (.*)", job), ["make release-tag"])

    def test_the_dependencies_pass_only_when_make_setup_packed_them(self):
        """id: R-177"""
        self.assertIn("hashFiles('build/deps/**') != ''", self.jobs["setup"])
        for name in ("build", "test", "docs"):
            job = " ".join(self.jobs[name].split())
            self.assertRegex(
                job,
                r"download-artifact@\S+ # \S+ with: pattern: deps merge-multiple: true path: build/deps",
                name,
            )

    def test_the_gradle_cache_steps_run_only_with_a_gradle_wrapper(self):
        """id: R-154"""
        for name in ("setup", "build", "test"):
            for step in re.split(r"(?m)^      - ", self.jobs[name]):
                if "Gradle cache" in step:
                    self.assertIn("hashFiles('gradlew') != ''", step, name)

    def test_setup_names_the_tool_image_once_for_every_job(self):
        """id: R-193"""
        env = self.text.split("\njobs:\n")[0]
        self.assertIn(
            "TOOL_IMAGE_TAR: /home/runner/.cache/regelwerk/tool-image.tar", env
        )
        self.assertEqual(self.text.count("run: make tool-image-sum\n"), 1)
        setup = self.jobs["setup"]
        self.assertIn("hashFiles('tools/Containerfile') != ''", setup)
        self.assertIn("tool-image: ${{ steps.tool-image-sum.outputs.sum }}\n", setup)
        self.assertIn("name: Save the tool image", setup)
        self.assertIn("steps.tool-image.outputs.cache-hit != 'true'", setup)
        for name in ("build", "test"):
            job = self.jobs[name]
            self.assertIn("if: needs.setup.outputs.tool-image != ''", job, name)
            self.assertIn(
                "key: tool-image-${{ runner.os }}-${{ needs.setup.outputs.tool-image }}",
                job,
                name,
            )
            self.assertNotIn("actions/cache/save", job)

    def test_the_test_report_artifact_holds_the_reports_of_every_module(self):
        """id: R-194"""
        upload = self.jobs["test"].split("name: report-test")[1]
        for line in (
            "build/test-results",
            "**/build/test-results",
            "**/build/reports",
            "!apm_modules/**",
            "!node_modules/**",
            "!.claude/**",
        ):
            self.assertIn(f"            {line}\n", upload)


class CollectionWorkflow(unittest.TestCase):
    def test_the_collection_checks_every_push_and_tags_after_a_merge_to_main(self):
        """id: R-182"""
        text = COLLECTION_CI.read_text(encoding="utf-8")
        found = jobs(text)
        for target in ("editorconfig", "format", "lint", "test"):
            self.assertIn(
                "      - if: steps.scope.outputs.tested != 'true'\n"
                f"        run: make {target}\n",
                found["test"],
            )
        tag = found["release-tag"]
        self.assertIn("    needs: test\n", tag)
        self.assertIn(
            "github.event_name == 'push' && github.ref == 'refs/heads/main'", tag
        )
        self.assertIn("      contents: write\n", tag)
        self.assertIn("fetch-depth: 0", tag)
        self.assertIn("      - run: make release-tag\n", tag)
        self.assertNotIn("contents: write", found["test"])

    def test_the_release_job_writes_the_github_release_after_the_tag(self):
        """id: R-205"""
        tag = jobs(COLLECTION_CI.read_text(encoding="utf-8"))["release-tag"]
        self.assertIn("      pull-requests: read\n", tag)
        self.assertLess(
            tag.index("      - run: make release-tag\n"),
            tag.index("      - run: make release-notes\n"),
        )
        self.assertLess(
            tag.index("      - run: make release-notes\n"),
            tag.index("      - run: make release-dispatch\n"),
        )
        self.assertIn("GH_TOKEN: ${{ github.token }}", tag)


class PinnedActions(unittest.TestCase):
    PINNED = re.compile(r"([\w.-]+/[\w./-]+)@([0-9a-f]{40}) # (v\d+\.\d+\.\d+)")

    def test_each_action_is_named_by_its_commit_and_its_version(self):
        """id: R-2026-12-29-9m9"""
        self.assertEqual(len(WORKFLOWS), 3)
        for path in WORKFLOWS:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(len(actions(text)), text.count("uses:"), path.name)
            for action in actions(text):
                with self.subTest(file=path.name, action=action):
                    self.assertRegex(action, rf"^{self.PINNED.pattern}$")

    def test_each_action_has_one_commit_in_every_workflow(self):
        """id: R-2026-12-29-9m9"""
        pins = {}
        for path in WORKFLOWS:
            for action in actions(path.read_text(encoding="utf-8")):
                name, commit, version = self.PINNED.match(action).groups()
                repository = "/".join(name.split("/")[:2])
                pins.setdefault(repository, set()).add((commit, version))
        several = {name: found for name, found in pins.items() if len(found) > 1}
        self.assertEqual(several, {})


if __name__ == "__main__":
    unittest.main()
