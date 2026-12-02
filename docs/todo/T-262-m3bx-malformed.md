---
id: T-262
title: "Test that malformed PM output lands in NEEDS_HUMAN"
status: not_started
priority: P1
produces: [tests/integration/test_m3b_exit.py]
blocked_by: [T-237]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-262 — Test that malformed PM output lands in NEEDS_HUMAN

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Two malformed outputs → NEEDS_HUMAN.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: malformed PM output lands in NEEDS_HUMAN
