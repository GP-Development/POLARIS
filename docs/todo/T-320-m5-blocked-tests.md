---
id: T-320
title: "Unit-test every blocked case asserting no merge call"
status: not_started
priority: P2
produces: [tests/unit/test_merge_blocked.py, docs/security/controls.md]
blocked_by: [T-315, T-316, T-317, T-318, T-319]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-320 — Unit-test every blocked case asserting no merge call

## Goal

No refactor can silently open a merge path.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] One test per gate and one for the flag; each asserts the fake GitHub saw no merge.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Unit tests for every blocked case assert no merge call.
- Security invariant(s): S5.
