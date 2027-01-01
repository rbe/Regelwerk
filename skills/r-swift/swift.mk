# The Swift targets of a project: swift and swift-tooling, and app-build of
# app.mk. A project includes this file after project.mk or sdlc.mk, from the
# installed skill, and does not keep a copy of the targets in its Makefile.
#
#     include .claude/skills/r-project-setup/project.mk
#     include .claude/skills/r-swift/swift.mk
#
# Swift runs through $(SWIFT), which is Podman on this machine. A project
# that sets SWIFT_IMAGE, SWIFT_CACHE, SWIFT_OPTS, SWIFT_RUN, or SWIFT
# before the include keeps its value. A project that only adds arguments
# sets SWIFT_RUN_ARGS and keeps this SWIFT_RUN.
#
# GNU Make 3.81. See project.mk for the rules of a recipe.

ifndef SWIFT_MK
SWIFT_MK := 1

SWIFT_IMAGE ?= docker.io/library/swift:6.4.4-bookworm
# The download cache of the packages is a volume of this project. Two
# projects on one machine do not share a volume.
SWIFT_CACHE ?= $(notdir $(CURDIR))
SWIFT_OPTS ?= -e HOME=/tmp -e CI \
	-v $(SWIFT_CACHE)-swiftpm:/tmp/.cache/org.swift.swiftpm \
	-v "$(CURDIR)":/work:Z -w /work
# SWIFT_RUN_ARGS holds extra podman run arguments of a project, such as -e
# variables. It comes after SWIFT_OPTS and PODMAN_NET_ARGS.
SWIFT_RUN_ARGS ?=
SWIFT_RUN ?= podman run --rm --quiet $(SWIFT_OPTS) $(PODMAN_NET_ARGS) $(SWIFT_RUN_ARGS) $(SWIFT_IMAGE)
SWIFT ?= $(SWIFT_RUN) swift
# Host mode (TOOLS=host of podman-python.mk): swift runs from PATH. It
# replaces the SWIFT_RUN and SWIFT that the project set before the include.
ifeq ($(value TOOLS),host)
SWIFT_RUN =
SWIFT = swift
endif

# The build folder of the package. It is not .build, which Xcode and an
# editor on the Mac use with another compiler.
SWIFT_SCRATCH = --scratch-path build/swift
# The files and folders that swift format reads. An app adds its folder:
# SWIFT_PATHS = Package.swift Sources Tests App
SWIFT_PATHS ?= Package.swift Sources Tests

# The recipe of COVERAGE_CMD: swift test runs once for each test target and
# writes the coverage that LLVM exports, swift_cover_map.py writes the
# Cobertura file and the coverage map, and diff-cover compares them. A test
# target is a folder of Tests/ whose name ends with Tests. A test file in
# another folder there fails the recipe, because no run would measure it.
SWIFT_COVERAGE ?= set -eu; \
	stray=$$(find Tests -name '*Tests.swift' ! -path 'Tests/*Tests/*'); \
	if [ -n "$$stray" ]; then printf '%s\n' "coverage: these test files stand in no folder Tests/<name>Tests/:" "$$stray" >&2; exit 1; fi; \
	rm -rf build/coverage/swift; mkdir -p build/coverage/swift; \
	report=$$($(SWIFT) test $(SWIFT_SCRATCH) --enable-code-coverage --show-codecov-path); \
	report="build/swift/$${report\#*/build/swift/}"; \
	for folder in Tests/*Tests/; do \
	  test=$$(basename "$$folder"); \
	  $(SWIFT) test $(SWIFT_SCRATCH) --enable-code-coverage --filter "^$$(printf '%s' "$$test" | tr '-' '_')\\."; \
	  cp "$$report" "build/coverage/swift/$$test.json"; \
	done; \
	$(PYTHON) .claude/skills/r-project-report/scripts/swift_cover_map.py; \
	REPORT=build/coverage/coverage.xml $(DIFF_COVER)

.PHONY: swift swift-tooling

# help-group: Tools
swift: ## Run swift in Podman on this machine. Set ARGS.
	@set -eu; \
	if [ -z "$(ARGS)" ]; then printf '%s\n' "swift: set ARGS to the swift arguments." >&2; exit 1; fi
	$(SWIFT) $(ARGS)

# One target for the Swift tooling, every step through Podman:
# 1. Package.swift, Sources/, and Tests/ (swift package init) when missing
# 2. .swift-format with the default rules when missing
# 3. .editorconfig from r-project-setup when missing
# 4. the lines of .gitignore, each when missing
# 5. make format-fix
# swift format comes with the Swift image, so nothing is installed.
# A file already in the project stays as it is.
swift-tooling: ## Set up Package.swift, swift format, EditorConfig, and .gitignore, then format
	@set -eu; \
	if [ ! -f Package.swift ]; then $(SWIFT) package $(SWIFT_SCRATCH) init --type library --name "$(NAME)"; fi; \
	if [ ! -f .swift-format ]; then mkdir -p build; $(SWIFT) format dump-configuration > build/swift-format; cp build/swift-format .swift-format; fi; \
	if [ ! -f .editorconfig ]; then cp .claude/skills/r-project-setup/templates/editorconfig .editorconfig; fi; \
	touch .gitignore; \
	for line in build/ .build/ .swiftpm/ xcuserdata/; do \
	  if ! grep -qx "$$line" .gitignore; then printf '%s\n' "$$line" >> .gitignore; fi; \
	done; \
	$(MAKE) --no-print-directory format-fix

# The target app-build stands in app.mk. Only a project that sets
# APP_PROJECT before this include has it, so a package without an app names
# no host target.
APP_PROJECT ?=
ifneq ($(strip $(APP_PROJECT)),)
include $(dir $(lastword $(MAKEFILE_LIST)))app.mk
endif

# help is the default goal. This fragment does not take it.
.DEFAULT_GOAL := help

endif
