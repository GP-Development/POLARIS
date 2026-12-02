---
id: T-339
title: "Add the bench criterion type"
status: not_started
priority: P3
produces: [polaris/verify/criteria.py, tests/unit/test_criteria.py]
blocked_by: [T-338]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-339 — Add the bench criterion type

## Goal

A task can require a benchmark result.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture with a `bench` criterion is checked.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `bench` criterion type
