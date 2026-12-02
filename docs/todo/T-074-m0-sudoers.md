---
id: T-074
title: "Write the nine sudoers lines for ops-agent"
status: not_started
priority: P0
produces: [deploy/system/sudoers/polaris-ops-agent, tests/unit/test_host_config_parsers.py, docs/security/controls.md]
blocked_by: [T-072]
updated: 2026-12-02
roadmap: "M0 — Hardening / Ops agent"
---

# T-074 — Write the nine sudoers lines for ops-agent

## Goal

`ops-agent` can sudo exactly the nine verb lines and nothing else.

## Who does it

**Both**

A privileged `deploy/system/` file the owner installs.

- Claude Code: writes the file and tests.
- Owner: installs it.

## Definition of done

- [ ] Nine explicit lines, one per verb with its exact argument.
- [ ] `visudo -c` passes in a parser test.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S11 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Sudoers: nine explicit lines, one per verb with its exact argument, for `ops-agent`.
- Security invariant(s): S11.
