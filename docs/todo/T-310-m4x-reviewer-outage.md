---
id: T-310
title: "Test that a reviewer outage turns auto-merge off rather than downgrading"
status: not_started
priority: P1
produces: [tests/integration/test_m4_exit.py]
blocked_by: [T-298, T-289]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-310 — Test that a reviewer outage turns auto-merge off rather than downgrading

## Goal

Exit-test row automated.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Reviewer unavailable → auto-merge off; no fallback to a cheaper model.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Exit test: a reviewer outage turns auto-merge off rather than downgrading.
