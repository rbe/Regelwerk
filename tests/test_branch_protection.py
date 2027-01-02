#!/usr/bin/env python3
"""branch-protection of protect.mk against a fake GitHub CLI."""

import json
import unittest

from tests import support

# The fake gh logs each call and keeps the body that a write sends. The
# repository o/old is now o/new, o/ruled has the ruleset 77, and any call on
# o/broken fails. The login ghost does not exist.
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$*" in
    *"repos/o/broken"*|*"users/ghost"*) echo "fake gh: HTTP 404" >&2; exit 1 ;;
    *"-X POST"*"/rulesets"*|*"-X PUT"*"/rulesets/77"*)
        cp build/branch-protection.json "$GH_LOG.json"; echo always ;;
    *"/rulesets/77 "*) echo "ruleset disabled, rules deletion, approvals 3, member ids 5" ;;
    *"repos/o/ruled/rulesets?"*) echo 77 ;;
    *"/rulesets?"*) ;;
    *"users/org --jq"*) ;;
    *"users/o --jq"*) echo 11 ;;
    *"users/second --jq"*) echo 22 ;;
    *"repos/org/team --jq"*) echo "org/team Organization main" ;;
    *"repos/o/old --jq"*) echo "o/new User master" ;;
    *"repos/o/"*) name=${2#repos/}; echo "$name User main" ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""


class BranchProtection(support.CollectionRepository):
    def setUp(self):
        super().setUp()
        self.path = support.fake_tool(self.root / "bin", "gh", FAKE_GH)
        self.log = self.root / "gh.log"

    def protect(self, *args, token="secret", **env):
        return self.make(
            "branch-protection",
            "TOOLS=host",
            "OWNER=o",
            *args,
            PATH=self.path,
            GH_LOG=str(self.log),
            GH_TOKEN=token,
            GITHUB_TOKEN="",
            **env,
        )

    def writes(self):
        if not self.log.exists():
            return []
        calls = self.log.read_text(encoding="utf-8").splitlines()
        return [" ".join(c.split()[1:4]) for c in calls if " -X " in c]

    def body(self):
        return json.loads((self.root / "gh.log.json").read_text(encoding="utf-8"))

    def test_without_apply_it_shows_the_plan_and_writes_nothing(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/one o/ruled")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("o/one, branch main", result.stdout)
        self.assertIn("no ruleset default-branch-protection", result.stdout)
        self.assertIn("ruleset disabled, rules deletion", result.stdout)
        self.assertIn("only o (id 11) may push and merge", result.stdout)
        self.assertIn("nothing written", result.stdout)
        self.assertEqual(self.writes(), [])

    def test_apply_lets_only_the_owner_push_and_asks_others_for_an_approval(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/one", APPLY="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.writes(), ["-X POST repos/o/one/rulesets"])
        body = self.body()
        self.assertEqual(body["enforcement"], "active")
        self.assertEqual(body["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])
        self.assertEqual(
            body["bypass_actors"],
            [{"actor_id": 11, "actor_type": "User", "bypass_mode": "always"}],
        )
        rules = {rule["type"]: rule.get("parameters") for rule in body["rules"]}
        self.assertEqual(
            set(rules), {"update", "pull_request", "non_fast_forward", "deletion"}
        )
        self.assertEqual(rules["pull_request"]["required_approving_review_count"], 1)

    def test_a_second_apply_updates_the_same_ruleset(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/ruled", APPLY="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.writes(), ["-X PUT repos/o/ruled/rulesets/77"])

    def test_members_and_approvals_come_from_the_variables(self):
        """id: R-2027-01-02-r38"""
        result = self.protect(
            "PROTECT_REPOS=o/one",
            "PROTECT_MEMBERS=o second",
            "PROTECT_APPROVALS=2",
            APPLY="1",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        body = self.body()
        self.assertEqual([a["actor_id"] for a in body["bypass_actors"]], [11, 22])
        rules = {rule["type"]: rule.get("parameters") for rule in body["rules"]}
        self.assertEqual(rules["pull_request"]["required_approving_review_count"], 2)

    def test_an_unknown_member_writes_nothing(self):
        """id: R-2027-01-02-r38"""
        result = self.protect(
            "PROTECT_REPOS=o/one", "PROTECT_MEMBERS=o ghost", APPLY="1"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.writes(), [])

    def test_a_name_without_owner_and_a_renamed_repository_are_found(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=old", APPLY="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("o/new, branch master", result.stdout)
        self.assertEqual(self.writes(), ["-X POST repos/o/new/rulesets"])

    def test_a_failed_repository_fails_after_every_repository_was_tried(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/broken o/one", APPLY="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("failed for o/broken.", result.stderr)
        self.assertEqual(self.writes(), ["-X POST repos/o/one/rulesets"])

    def test_no_token_or_a_wrong_number_stops_before_any_call(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/one", token="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set GH_TOKEN", result.stderr)
        result = self.protect("PROTECT_REPOS=o/one", "PROTECT_APPROVALS=many")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("a number from 0 to 10", result.stderr)
        self.assertFalse(self.log.exists())

    def test_the_repository_of_the_project_is_the_default(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("NAME=mine")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("o/mine, branch main", result.stdout)

    def test_only_the_ruleset_of_this_name_in_this_repository_is_read(self):
        """id: R-2027-01-02-r38"""
        self.protect("PROTECT_REPOS=o/ruled", APPLY="1")
        calls = self.log.read_text(encoding="utf-8").splitlines()
        listing = [c for c in calls if "/rulesets?" in c]
        self.assertEqual(len(listing), 1)
        self.assertIn("includes_parents=false", listing[0])
        self.assertIn('select(.name == "default-branch-protection")', listing[0])
        shown = [c for c in calls if c.startswith("api repos/o/ruled/rulesets/77")]
        self.assertIn("required_approving_review_count", shown[0])
        self.assertIn("actor_id", shown[0])

    def test_a_ruleset_without_a_member_is_never_written(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=org/team", APPLY="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set PROTECT_MEMBERS", result.stderr)
        result = self.protect(
            "PROTECT_REPOS=org/team", "PROTECT_MEMBERS=org", APPLY="1"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("org is no user", result.stderr)
        self.assertEqual(self.writes(), [])

    def test_blank_members_mean_the_owner(self):
        """id: R-2027-01-02-r38"""
        result = self.protect("PROTECT_REPOS=o/one", APPLY="1", PROTECT_MEMBERS="  ")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([a["actor_id"] for a in self.body()["bypass_actors"]], [11])

    def test_a_value_that_is_no_name_stops_before_any_call(self):
        """id: R-2027-01-02-r38"""
        for value in ("*", "o/a;id", "o/a'b", 'o/a"b', "/one", "o/", "a/b/c"):
            with self.subTest(value=value):
                result = self.protect(f"PROTECT_REPOS={value}", APPLY="1")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("branch-protection:", result.stderr)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
