---
id: T-286
title: "Allow two repair jobs per failure cycle"
status: not_started
priority: P1
produces: [polaris/core/repair.py, tests/unit/test_repair.py]
blocked_by: [T-284]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-286 — Allow two repair jobs per failure cycle

## Goal

A failing task escalates instead of looping.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Third failure → NEEDS_HUMAN.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: two per failure cycle.
