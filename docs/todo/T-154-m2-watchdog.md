---
id: T-154
title: "Kill a RUNNING unit after 10 minutes with no transcript growth"
status: not_started
priority: P0
produces: [polaris/core/watchdog.py, tests/unit/test_watchdog.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-154 — Kill a RUNNING unit after 10 minutes with no transcript growth

## Goal

A hung agent cannot hold the single job slot.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake clock and transcript: kill after 10 minutes of no growth.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Watchdog — kill a RUNNING unit after 10 min with no transcript growth
