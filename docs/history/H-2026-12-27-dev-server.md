---
id: H-2026-12-27-dev-server
title: Dev server from the source
adrs: [R-2026-12-27-ff2, R-115]
skills: [r-develop, r-review, r-shell, r-node, r-security, r-ux-ui-design]
roadmap: []
proposals: []
---

# Dev server from the source

## Plan

`r-plan` was not invoked: the owner asked for a shared `make dev` if the check shows a use. Three projects have a dev server. Two of them need npm on the host, and one copies the `podman run` arguments.

## Develop

`node.mk` gives `dev` when `DEV_SERVER = 1`. The short `make help` names it. Declined: a separate container port, because the server then prints a wrong address.

## Review

`make gates` passed in the cloud, in Podman. `make dev` ran a real Vite page: the port was open on `127.0.0.1` only, a changed file showed at once, and Ctrl-C removed the container.

- security: one listener, on the loopback address. No secret, no input.
- ux: the help text names the port and how to stop.
- privacy, api, observability, performance: no such part in this change.

Not tested: macOS, and GNU Make 3.81. Left alone: the projects adopt the target after the next release.
