---
id: T-167
title: "Take a pg_dump before each deploy"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/integration/test_deploy.py]
blocked_by: [T-165]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-167 — Take a pg_dump before each deploy

## Goal

Every migration has a restore point.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The dump exists before migrate runs.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: pre-deploy `pg_dump`
