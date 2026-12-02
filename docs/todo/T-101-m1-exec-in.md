---
id: T-101
title: "Write in/ job files atomically in the local executor"
status: not_started
priority: P0
produces: [polaris/executor/local.py, tests/unit/test_executor.py]
blocked_by: [T-100]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-101 — Write in/ job files atomically in the local executor

## Goal

A job never sees a half-written input file.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Files are written to a temp name and renamed.
- [ ] A crash mid-write leaves no partial file (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the local executor writes `in/` files atomically
