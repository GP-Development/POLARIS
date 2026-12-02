---
id: T-354
title: "Keep the domain allowlist in the DB with approval cards"
status: not_started
priority: P2
produces: [migrations/0004_domains.sql, polaris/core/domains.py, deploy/system/squid/squid.conf, tests/unit/test_domains.py, docs/security/controls.md]
blocked_by: [T-343, T-213]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-354 — Keep the domain allowlist in the DB with approval cards

## Goal

New domains are approved by the owner on the phone and applied by hand.

## Who does it

**Both**

Changing which hosts the agent can reach changes the Squid allowlist, a `deploy/system/` file the owner applies.

- Claude Code: writes the table, cards and generated allowlist diff.
- Owner: approves domains and applies the Squid change.

## Definition of done

- [ ] An approved domain produces a reviewed allowlist change; nothing changes Squid automatically.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S2 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Domain allowlist in the DB with approval cards
- Security invariant(s): S2.
