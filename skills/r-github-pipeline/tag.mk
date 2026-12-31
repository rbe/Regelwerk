# The version tag of a project. sdlc.mk includes this file, and so does a
# Makefile that needs the tag without the pipeline, such as the Makefile
# of the skill collection. Include it after project.mk of r-project-setup.
#
# The project sets
#   TAG_VERSION_FILE  the file whose version becomes the tag vX.Y.Z, such
#                     as package.json, pyproject.toml, or apm.yml. Empty
#                     by default: then the owner tags by hand.
#
# The CI job release-tag runs release-tag on a push to the default branch,
# after the other jobs passed. So the merge of a pull request that raises
# the version creates the tag. A tag pushed with the token of the workflow
# starts no other workflow. When CI does not run, the owner runs the same
# target on the tip of the default branch.

ifndef TAG_MK
TAG_MK := 1

TAG_VERSION_FILE ?=
# The remote that receives the tag.
RELEASE_REMOTE ?= origin
# Outside CI, this command checks the tag $$tag before release-tag creates
# it. sdlc.mk sets it to check-tag.
TAG_CHECK ?= true

# Prints the version of a file: the first line whose key is version, as
# YAML, TOML, or JSON writes it. Prints nothing when that value is not
# MAJOR.MINOR.PATCH.
TAG_READ_VERSION = sed -n '/^[[:space:]]*"\{0,1\}version"\{0,1\}[[:space:]]*[:=]/{s/^[^:=]*[:=][[:space:]]*"\{0,1\}\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)"\{0,1\}[[:space:]]*,\{0,1\}[[:space:]]*$$/\1/p;q;}'

.PHONY: release-tag

# help-group: Delivery
release-tag: ## Tag HEAD with the version of TAG_VERSION_FILE when it is higher than the newest v* tag, and push the tag
	@set -eu; \
	file="$(TAG_VERSION_FILE)"; \
	if [ -z "$$file" ]; then printf '%s\n' "release-tag: TAG_VERSION_FILE is empty, so the owner tags by hand. Nothing tagged."; exit 0; fi; \
	if [ ! -f "$$file" ]; then printf '%s\n' "release-tag: the file $$file of TAG_VERSION_FILE is missing." >&2; exit 1; fi; \
	version=$$($(TAG_READ_VERSION) "$$file"); \
	if [ -z "$$version" ]; then printf '%s\n' "release-tag: $$file has no version of the form MAJOR.MINOR.PATCH." >&2; exit 1; fi; \
	tag="v$$version"; \
	if git rev-parse -q --verify "refs/tags/$$tag" >/dev/null; then printf '%s\n' "release-tag: the tag $$tag exists. Nothing tagged."; exit 0; fi; \
	newest=$$(git tag -l 'v[0-9]*' | sed -n 's/^v\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)$$/\1/p' | $(SEMVER_MAX)); \
	if [ -n "$$newest" ]; then \
	  top=$$(printf '%s\n%s\n' "$$newest" "$$version" | $(SEMVER_MAX)); \
	  if [ "$$top" != "$$version" ]; then printf '%s\n' "release-tag: version $$version of $$file is not higher than the newest tag v$$newest. Nothing tagged."; exit 0; fi; \
	fi; \
	if [ "$${CI:-}" != true ]; then $(TAG_CHECK); fi; \
	name=$$(git config user.name || printf '%s' '$(BOT_NAME)'); email=$$(git config user.email || printf '%s' '$(BOT_EMAIL)'); \
	git -c user.name="$$name" -c user.email="$$email" tag -a "$$tag" -m "Release $$tag" HEAD; \
	if ! git push "$(RELEASE_REMOTE)" "refs/tags/$$tag"; then \
	  git tag -d "$$tag" >/dev/null; \
	  printf '%s\n' "release-tag: the push of $$tag failed, so the local tag is removed. Run git fetch --tags, then make release-tag again." >&2; exit 1; \
	fi; \
	printf '%s\n' "release-tag: created and pushed $$tag."

endif
