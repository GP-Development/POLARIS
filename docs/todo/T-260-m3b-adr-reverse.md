---
id: T-260
title: "Make every PM approval reversible"
status: not_started
priority: P1
produces: [polaris/ai/decisions.py, tests/unit/test_decisions.py]
blocked_by: [T-259]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-260 — Make every PM approval reversible

## Goal

The owner can undo a PM decision.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A reversal command restores the prior state and is logged.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: and reversible.
