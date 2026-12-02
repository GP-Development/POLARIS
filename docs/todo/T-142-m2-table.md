---
id: T-142
title: "Define the transition table as data"
status: not_started
priority: P0
produces: [polaris/core/transitions.py, tests/unit/test_transitions.py]
blocked_by: [T-141]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-142 — Define the transition table as data

## Goal

Every state's owner, max dwell and timeout action live in one table.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The table is typed data, not code branches.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Transition table as data — every state's owner, max dwell and timeout action
