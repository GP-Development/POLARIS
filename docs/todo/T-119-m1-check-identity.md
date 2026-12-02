---
id: T-119
title: "Add the identity collect-time check"
status: not_started
priority: P0
produces: [polaris/verify/checks.py, tests/unit/test_verify_identity.py, docs/security/controls.md]
blocked_by: [T-111]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-119 — Add the identity collect-time check

## Goal

No project name, email or other identifying string from the host denylist reaches GitHub.

## Who does it

**Both**

The code is repo work; the real denylist lives on the host and only the owner writes it (S12).

- Claude Code: writes the check with a fixture denylist.
- Owner: writes the real denylist file on the host.

## Definition of done

- [ ] A planted fictional name and email are rejected (test with a fixture denylist).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S12 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the eight checks: identity
- Security invariant(s): S12.
