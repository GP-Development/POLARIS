---
id: T-321
title: "Have the PM make the merge call"
status: not_started
priority: P2
produces: [polaris/ai/merge_call.py, tests/unit/test_merge_call.py]
blocked_by: [T-314, T-245]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-321 — Have the PM make the merge call

## Goal

The PM's judgement is recorded for every PR.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The PM call is a validated record, never a merge.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: The PM makes the merge call
