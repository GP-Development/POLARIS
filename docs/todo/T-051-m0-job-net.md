---
id: T-051
title: "Write the job unit's network isolation settings"
status: done
priority: P0
produces: [deploy/system/systemd/polaris-job@.service, tests/unit/test_host_config_static.py, docs/runbook.md, docs/security/controls.md]
blocked_by: [T-029]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-051 — Write the job unit's network isolation settings

## Goal

A job unit can reach only localhost and must use the proxy.

## Who does it

**Both**

It is a `deploy/system/` file: Claude Code writes it, the owner applies it.

- Claude Code: writes the unit's network lines and their test.
- Owner: installs the unit (see the install TODO).

## Definition of done

- [x] `IPAddressDeny=any`, `IPAddressAllow=localhost` and `HTTPS_PROXY=http://127.0.0.1:3128` are set.
- [x] A static test asserts each value.
- [x] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [x] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] `docs/security/controls.md` has a row for this control naming S2 and its test.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `polaris-job@.service`: ... `IPAddressDeny=any`, `IPAddressAllow=localhost`, `HTTPS_PROXY=...`
- Security invariant(s): S2.
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
