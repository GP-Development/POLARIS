---
id: T-103
title: "Validate the job ID in the job runner"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/unit/test_runner.py]
blocked_by: [T-100]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-103 — Validate the job ID in the job runner

## Goal

A malformed job ID can never become a path or a unit name.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Path separators, `..` and over-long IDs are refused (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Job runner (as `claude-svc`) — validate job ID
