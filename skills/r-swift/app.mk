# The target app-build of a Swift project with an app. swift.mk includes
# this file when APP_PROJECT is set.
#
# The app needs Xcode, which runs only on macOS, so app-build is a target
# of HOST_TARGETS. It builds APP_SCHEME of APP_PROJECT for each platform of
# APP_PLATFORMS and signs nothing, so it needs no Apple account and no
# secret. The workflow apple-app.yml runs it on a macOS runner.
#
# GNU Make 3.81. See project.mk for the rules of a recipe.

APP_SCHEME ?= $(basename $(notdir $(APP_PROJECT)))
# Words of xcodebuild, with _ in place of a space.
APP_PLATFORMS ?= macOS iOS_Simulator
XCODEBUILD ?= xcodebuild

.PHONY: app-build

# help-group: Tools
app-build: ## Host: Build the app with Xcode on a Mac, without signing
	@set -eu; \
	if ! command -v $(XCODEBUILD) >/dev/null 2>&1; then printf '%s\n' "app-build: xcodebuild is missing. This target needs a Mac with Xcode. Without one, push the branch: the workflow apple-app.yml runs it." >&2; exit 1; fi; \
	for platform in $(APP_PLATFORMS); do \
	  name=$$(printf '%s' "$$platform" | tr '_' ' '); \
	  printf 'app-build: %s for %s\n' "$(APP_SCHEME)" "$$name"; \
	  $(XCODEBUILD) -quiet -project "$(APP_PROJECT)" -scheme "$(APP_SCHEME)" \
	    -destination "generic/platform=$$name" -derivedDataPath build/xcode \
	    CODE_SIGNING_ALLOWED=NO build; \
	done
