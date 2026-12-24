---
id: T-072
title: "Write the agent-ops script with a case over the nine verbs"
status: done
priority: P0
produces: [deploy/system/agent-ops/agent-ops, tests/unit/test_agent_ops.py, docs/security/controls.md]
blocked_by: [T-071]
updated: 2026-12-24
roadmap: "M0 — Hardening / Ops agent"
---

# T-072 — Write the agent-ops script with a case over the nine verbs

## Goal

The ops agent's only power is a fixed list of verbs, and no argument reaches a shell.

## Who does it

**Both**

A privileged `deploy/system/` file the owner installs as root.

- Claude Code: writes the script and tests.
- Owner: installs it (see the install TODO).

## Definition of done

- [x] Each verb runs a fixed command; unknown verbs and extra arguments exit non-zero.
- [x] Tests feed shell metacharacters and see them refused.
- [x] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S11 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `/usr/local/lib/agent-ops/agent-ops`: a `case` over the nine verbs; no argument reaches a shell.
- Security invariant(s): S11.
- 2026-12-24: merged in PR #27; CI passed (roadmap-check, host-config-check, docs-check).
