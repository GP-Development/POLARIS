---
id: T-171
title: "Roll back automatically and mark a bad release"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/integration/test_deploy.py]
blocked_by: [T-170]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-171 — Roll back automatically and mark a bad release

## Goal

A broken release restores the previous one and is never retried.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Failed health check → previous symlink and dump restored; release marked bad.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: automatic rollback and mark-bad.
