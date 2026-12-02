---
id: T-135
title: "Test that a planted project name and email are rejected at collect (S12)"
status: not_started
priority: P0
produces: [tests/invariants/test_s12_identity.py, docs/security/controls.md]
blocked_by: [T-119]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Exit test"
---

# T-135 — Test that a planted project name and email are rejected at collect (S12)

## Goal

S12 at collect has an automated test.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixture denylist entries in a commit are rejected.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S12 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: S12: planted project name and email rejected
- Security invariant(s): S12.
