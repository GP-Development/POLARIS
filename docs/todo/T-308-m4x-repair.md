---
id: T-308
title: "Test that a broken task is repaired or escalated within two attempts"
status: not_started
priority: P1
produces: [tests/integration/test_m4_exit.py]
blocked_by: [T-286]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-308 — Test that a broken task is repaired or escalated within two attempts

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixture fails twice → NEEDS_HUMAN; fails once → repaired.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: a broken task is repaired or escalated within two attempts
