---
id: T-252
title: "Route NEEDS_INPUT from Dispatch to the PM to the owner"
status: not_started
priority: P1
produces: [polaris/core/needs_input.py, tests/unit/test_needs_input.py]
blocked_by: [T-251, T-246]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-252 — Route NEEDS_INPUT from Dispatch to the PM to the owner

## Goal

Each question goes to the cheapest party able to answer it.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each hop tested with fakes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Dispatch answers or escalates to the PM, the PM to the owner
