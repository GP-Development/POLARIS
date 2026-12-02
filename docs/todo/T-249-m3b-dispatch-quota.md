---
id: T-249
title: "Count Dispatch toward quota parking"
status: not_started
priority: P1
produces: [polaris/ai/dispatch.py, tests/unit/test_dispatch.py]
blocked_by: [T-246, T-151]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-249 — Count Dispatch toward quota parking

## Goal

Dispatch uses the same subscription and is parked like a job.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A quota hit during Dispatch parks the task.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: counts toward quota parking.
