---
id: T-240
title: "Keep the ops agent in no NEEDS_HUMAN class"
status: not_started
priority: P1
produces: [tests/unit/test_needs_human.py, docs/security/controls.md]
blocked_by: [T-238]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-240 — Keep the ops agent in no NEEDS_HUMAN class

## Goal

The ops agent can never decide anything.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A test asserts no class names the ops agent.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S11 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the ops agent is in none.
- Security invariant(s): S11.
