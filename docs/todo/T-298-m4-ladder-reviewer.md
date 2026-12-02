---
id: T-298
title: "Never downgrade the reviewer"
status: not_started
priority: P1
produces: [polaris/ai/budget.py, tests/unit/test_budget.py]
blocked_by: [T-297]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-298 — Never downgrade the reviewer

## Goal

Review quality is not traded for money.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The reviewer call class is exempt at every step (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the reviewer never downgrades.
