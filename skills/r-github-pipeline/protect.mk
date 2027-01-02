# The protection of the default branch on GitHub. gh.mk includes this
# file, so the Makefile of the skill collection has it too.
#
# branch-protection shows one ruleset for the default branch of each
# repository. APPLY=1 writes it. The ruleset holds these rules:
#   update            only a member pushes to the branch or merges into it
#   pull_request      a pull request of anyone else needs approvals first
#   non_fast_forward  no force push
#   deletion          the branch stays
# A member bypasses all of them. GitHub lets no author approve their own
# pull request, so without the bypass the owner could not merge their own.
# The ruleset names ~DEFAULT_BRANCH, so it follows a renamed branch. Tags
# and other rulesets stay as they are.
#
# A project or the command line sets:
#   REPOS              the repositories, as owner/name or as name of OWNER,
#                      separated by spaces. Default GH_REPO.
#   PROTECT_MEMBERS    the GitHub logins that may push and merge. Default the
#                      owner of each repository.
#   PROTECT_APPROVALS  the approvals that a pull request needs. Default 1.
#
# The token needs the permission Administration write on each repository.

ifndef PROTECT_MK
PROTECT_MK := 1

REPOS ?= $(GH_REPO)
PROTECT_MEMBERS ?=
PROTECT_APPROVALS ?= 1
PROTECT_RULESET = default-branch-protection
PROTECT_BODY = build/branch-protection.json

.PHONY: branch-protection

# Sets actors to the bypass list of the logins in $members. Fails when
# GitHub does not know a login.
define PROTECT_ACTORS
actors=""; \
for login in $$members; do \
  user_id=$$($(GH) api "users/$$login" --jq .id) || return 1; \
  actors="$$actors$${actors:+,}{\"actor_id\":$$user_id,\"actor_type\":\"User\",\"bypass_mode\":\"always\"}"; \
done
endef

# Writes the ruleset to PROTECT_BODY. Needs actors.
define PROTECT_WRITE_BODY
printf '%s\n' "{\"name\":\"$(PROTECT_RULESET)\",\"target\":\"branch\",\"enforcement\":\"active\",\"bypass_actors\":[$$actors],\"conditions\":{\"ref_name\":{\"include\":[\"~DEFAULT_BRANCH\"],\"exclude\":[]}},\"rules\":[{\"type\":\"update\",\"parameters\":{\"update_allows_fetch_and_merge\":false}},{\"type\":\"pull_request\",\"parameters\":{\"required_approving_review_count\":$(PROTECT_APPROVALS),\"dismiss_stale_reviews_on_push\":true,\"require_code_owner_review\":false,\"require_last_push_approval\":false,\"required_review_thread_resolution\":false}},{\"type\":\"non_fast_forward\"},{\"type\":\"deletion\"}]}" > $(PROTECT_BODY)
endef

# protect_repository repo shows the ruleset of one repository, and writes it
# with APPLY=1. GitHub answers the old name of a renamed repository with a
# redirect, so the function reads the current name first.
define PROTECT_FUNCTION
protect_repository() { \
  found=$$($(GH) api "repos/$$1" --jq '.full_name + " " + .default_branch') || return 1; \
  full=$${found%% *}; \
  members="$(PROTECT_MEMBERS)"; members="$${members:-$${full%%/*}}"; \
  $(PROTECT_ACTORS); \
  ruleset=$$($(GH) api "repos/$$full/rulesets?includes_parents=false&per_page=100" --jq '.[] | select(.name == "$(PROTECT_RULESET)") | .id') || return 1; \
  current="no ruleset $(PROTECT_RULESET)"; \
  if [ -n "$$ruleset" ]; then \
    current=$$($(GH) api "repos/$$full/rulesets/$$ruleset" --jq '"ruleset " + .enforcement + ", rules " + ([.rules[].type] | join(" ")) + ", " + ((.bypass_actors // []) | length | tostring) + " members"') || return 1; \
  fi; \
  printf '%s\n' "$$full, branch $${found#* }" "  now:     $$current" \
    "  planned: only $$members may push and merge, a pull request of anyone else needs approvals: $(PROTECT_APPROVALS)"; \
  if [ "$${APPLY:-}" != 1 ]; then return 0; fi; \
  $(PROTECT_WRITE_BODY) || return 1; \
  if [ -n "$$ruleset" ]; then set -- PUT "repos/$$full/rulesets/$$ruleset"; else set -- POST "repos/$$full/rulesets"; fi; \
  bypass=$$($(GH) api -X "$$1" "$$2" --input $(PROTECT_BODY) --jq '.current_user_can_bypass // "unknown"') || return 1; \
  printf '%s\n' "  written. Bypass of the login of this token: $$bypass"; \
}
endef

# help-group: Delivery
branch-protection: ## Show the protection of the default branch: only PROTECT_MEMBERS push and merge. APPLY=1 writes it, REPOS= names the repositories
	@set -eu; \
	repos="$(REPOS)"; \
	case " $$repos " in "  "|*" / "*) echo "branch-protection: set REPOS, as REPOS='owner/one owner/two'." >&2; exit 1 ;; esac; \
	if [ -z "$${GH_TOKEN:-}$${GITHUB_TOKEN:-}" ]; then echo "Set GH_TOKEN or GITHUB_TOKEN. gh reads no other login." >&2; exit 1; fi; \
	case "$(PROTECT_APPROVALS)" in [0-9]|10) ;; *) echo "branch-protection: PROTECT_APPROVALS is a number from 0 to 10." >&2; exit 1 ;; esac; \
	$(THIS_MAKE) --no-print-directory gh-image; \
	mkdir -p build; \
	$(PROTECT_FUNCTION); \
	failed=""; \
	for repo in $$repos; do \
	  case "$$repo" in */*) ;; *) repo="$(OWNER)/$$repo" ;; esac; \
	  protect_repository "$$repo" || failed="$$failed $$repo"; \
	done; \
	if [ -n "$$failed" ]; then echo "branch-protection: failed for$$failed. The message of GitHub stands above." >&2; exit 1; fi; \
	if [ "$${APPLY:-}" != 1 ]; then echo "branch-protection: nothing written. APPLY=1 writes it."; fi

endif
