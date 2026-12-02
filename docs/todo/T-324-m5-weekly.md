---
id: T-324
title: "Send a weekly report comparing PM call, policy result and owner action"
status: not_started
priority: P2
produces: [polaris/ai/shadow_report.py, tests/unit/test_shadow_report.py]
blocked_by: [T-323]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-324 — Send a weekly report comparing PM call, policy result and owner action

## Goal

The owner can judge whether to trust auto-merge.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The report shows agreement per PR and the overall rate.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a weekly report compares the PM's call, the policy result and the owner's action.
