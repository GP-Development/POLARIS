---
id: T-152
title: "Send a task to NEEDS_HUMAN after three parks in a row"
status: not_started
priority: P0
produces: [polaris/core/quota.py, tests/unit/test_quota.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-152 — Send a task to NEEDS_HUMAN after three parks in a row

## Goal

Quota parking: three parks in a row → NEEDS_HUMAN.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A recorded fixture drives the case in a test.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Quota parking — three parks in a row → NEEDS_HUMAN
