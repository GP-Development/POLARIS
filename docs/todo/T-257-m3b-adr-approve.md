---
id: T-257
title: "Let the PM approve ADRs on its authority list"
status: not_started
priority: P1
produces: [polaris/ai/decisions.py, tests/unit/test_decisions.py]
blocked_by: [T-256, T-245]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-257 — Let the PM approve ADRs on its authority list

## Goal

Routine decisions do not wait for the owner.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Off-list ADR → owner; on-list → PM approval row.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the PM may approve ADRs on its authority list
