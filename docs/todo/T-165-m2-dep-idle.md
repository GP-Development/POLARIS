---
id: T-165
title: "Wait for idle before deploying"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/unit/test_deploy.py]
blocked_by: [T-159, T-147]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-165 — Wait for idle before deploying

## Goal

A deploy never interrupts a running job.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] With a fake running job the deploy waits.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: wait for idle
