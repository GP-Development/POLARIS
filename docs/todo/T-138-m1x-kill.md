---
id: T-138
title: "Test that killing polaris during RUNNING recovers with no duplicate push or PR"
status: not_started
priority: P0
produces: [tests/integration/test_kill_recovery.py]
blocked_by: [T-127, T-128, T-129, T-130]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Exit test"
---

# T-138 — Test that killing polaris during RUNNING recovers with no duplicate push or PR

## Goal

Restart recovery is proven automatically.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Kill at each step of a fake run; exactly one push and one PR result.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Killing `polaris` during RUNNING recovers cleanly, with no duplicate push or PR.
