---
id: T-239
title: "Reject unmapped NEEDS_HUMAN codes at startup"
status: not_started
priority: P1
produces: [polaris/core/startup.py, tests/unit/test_needs_human.py]
blocked_by: [T-238]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-239 — Reject unmapped NEEDS_HUMAN codes at startup

## Goal

A new code cannot ship without a decision class.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] An unmapped code stops startup with a message.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a startup check rejects unmapped codes
