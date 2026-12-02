---
id: T-130
title: "Check unconfirmed side effects against GitHub before any retry"
status: not_started
priority: P0
produces: [polaris/core/recovery.py, tests/integration/test_recovery.py]
blocked_by: [T-125, T-124]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-130 — Check unconfirmed side effects against GitHub before any retry

## Goal

After a restart: Unconfirmed side effects are checked against GitHub before any retry..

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

- Roadmap line covered: Restart recovery — Unconfirmed side effects are checked against GitHub before any retry.
