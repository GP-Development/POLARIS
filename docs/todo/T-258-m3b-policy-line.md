---
id: T-258
title: "Make the policy engine decide which side of the always-owner line a change falls on"
status: not_started
priority: P1
produces: [polaris/core/policy.py, tests/unit/test_policy.py, docs/security/controls.md]
blocked_by: [T-257]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-258 — Make the policy engine decide which side of the always-owner line a change falls on

## Goal

The PM cannot widen its own authority.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixtures on each side of the line are routed correctly.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the policy engine decides which side of the always-owner line a change falls on
- Security invariant(s): S5.
