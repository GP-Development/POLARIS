---
id: T-322
title: "Gate the PM's merge call with the policy engine"
status: not_started
priority: P2
produces: [polaris/core/policy.py, tests/unit/test_policy.py]
blocked_by: [T-321, T-258]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-322 — Gate the PM's merge call with the policy engine

## Goal

The PM cannot merge past policy.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Policy refusal overrides a PM yes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the policy engine gates it
