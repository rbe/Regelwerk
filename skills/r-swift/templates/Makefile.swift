# The Makefile of a Swift project on project.mk, from the template of the
# r-swift skill.
#
# Swift runs through $(SWIFT), which is Podman on this machine. swift
# format is the formatter. The compiler is the linter, with each warning as
# an error. A project with no integration entry keeps that command as
# `true`.
#
# The targets swift, swift-tooling, and app-build come from swift.mk of the
# r-swift skill. A new project, or a project with no Package.swift yet, runs
#   make swift-tooling
# once.
#
# coverage and test-changed fail until the first unit test exists.

# $(SWIFT) and $(SWIFT_RUN) come from swift.mk, with SWIFT_IMAGE,
# SWIFT_CACHE, SWIFT_OPTS, and SWIFT_RUN_ARGS. A project that needs another
# value sets the variable before the include of swift.mk.

# A project with an app sets these three lines and adds the folder of the
# app to SWIFT_PATHS. references/app.md of the r-swift skill explains them.
#   APP_PROJECT = App/App.xcodeproj
#   HOST_TARGETS = app-build
#   SWIFT_PATHS = Package.swift Sources Tests App

SETUP_CMD = $(SWIFT) package $(SWIFT_SCRATCH) resolve
BUILD_CMD = $(SWIFT) build $(SWIFT_SCRATCH)
TEST_CMD = $(SWIFT) test $(SWIFT_SCRATCH)
INTEGRATION_CMD = true
FORMAT_CMD = $(SWIFT) format lint --strict --recursive $(SWIFT_PATHS)
FORMAT_FIX_CMD = $(SWIFT) format --in-place --recursive $(SWIFT_PATHS)
LINT_CMD = $(SWIFT) build --scratch-path build/swift-lint --build-tests -Xswiftc -warnings-as-errors
COVERAGE_CMD = $(SWIFT_COVERAGE)
TEST_CHANGED_RUNNER = $(SWIFT) test $(SWIFT_SCRATCH)
TEST_CHANGED_ARG = --filter

include .claude/skills/r-project-setup/project.mk
include .claude/skills/r-swift/swift.mk

# Project targets.
