---
id: T-127
title: "Recover a RUNNING job with an active unit by watching it"
status: not_started
priority: P0
produces: [polaris/core/recovery.py, tests/integration/test_recovery.py]
blocked_by: [T-125, T-124]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-127 — Recover a RUNNING job with an active unit by watching it

## Goal

After a restart: RUNNING with active unit → watch.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A test sets up the state and checks the outcome and that no call is duplicated.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Restart recovery — RUNNING with active unit → watch
