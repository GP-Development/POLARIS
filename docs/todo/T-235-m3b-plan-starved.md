---
id: T-235
title: "Start a planning pass after 6 h of empty queue"
status: not_started
priority: P1
produces: [polaris/ai/pm.py, tests/unit/test_pm.py]
blocked_by: [T-236]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-235 — Start a planning pass after 6 h of empty queue

## Goal

A planning pass runs when the queue is starved for 6 h.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The trigger is tested with a fake clock and fake PM.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Planning pass — when the queue is starved for 6 h
