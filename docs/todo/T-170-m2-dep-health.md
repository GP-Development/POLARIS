---
id: T-170
title: "Health-check the new release by its heartbeat"
status: not_started
priority: P0
produces: [polaris/deploy/health.py, tests/unit/test_deploy_health.py]
blocked_by: [T-169]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-170 — Health-check the new release by its heartbeat

## Goal

A release is only kept if the new process heartbeats.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture with no heartbeat fails the check.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: heartbeat health check
