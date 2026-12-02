---
id: T-331
title: "Record a merge as intended before the call and confirmed after"
status: not_started
priority: P2
produces: [polaris/github/merge.py, tests/integration/test_merge_effects.py]
blocked_by: [T-330]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-331 — Record a merge as intended before the call and confirmed after

## Goal

A crash during merge is recoverable.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] side_effects row before and after (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Merge recorded as intended before the call and confirmed after
