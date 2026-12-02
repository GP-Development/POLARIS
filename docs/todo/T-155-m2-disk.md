---
id: T-155
title: "Refuse to launch with less than 10 GB free disk"
status: not_started
priority: P0
produces: [polaris/core/watchdog.py, tests/unit/test_watchdog.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-155 — Refuse to launch with less than 10 GB free disk

## Goal

A full disk cannot corrupt a job or the database.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fake 9 GB free blocks launch with a reason.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: 10 GB free-disk guard before launch.
