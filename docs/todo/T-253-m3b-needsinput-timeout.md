---
id: T-253
title: "Give each NEEDS_INPUT hop a dwell timeout"
status: not_started
priority: P1
produces: [polaris/core/transitions.py, tests/unit/test_transitions.py]
blocked_by: [T-252, T-142]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-253 — Give each NEEDS_INPUT hop a dwell timeout

## Goal

A question never waits forever.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each hop escalates on timeout (fake clock).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: each hop has a dwell timeout.
