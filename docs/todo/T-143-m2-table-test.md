---
id: T-143
title: "Test that every non-terminal state has an exit"
status: not_started
priority: P0
produces: [tests/unit/test_transitions.py]
blocked_by: [T-142]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-143 — Test that every non-terminal state has an exit

## Goal

No task can get stuck forever in a state with no way out.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The test fails if a non-terminal state other than AWAITING_APPROVAL lacks a timeout action.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a test fails if a non-terminal state lacks an exit (except AWAITING_APPROVAL).
