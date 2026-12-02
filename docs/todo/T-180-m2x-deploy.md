---
id: T-180
title: "Test that a release with a migration deploys itself and a broken one rolls back"
status: not_started
priority: P0
produces: [tests/integration/test_self_deploy.py]
blocked_by: [T-171]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-180 — Test that a release with a migration deploys itself and a broken one rolls back

## Goal

Self-deploy and rollback are proven automatically.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture release migrates and switches; a broken health check rolls back and is marked bad.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: A test release with a migration deploys itself after merge; a broken health check rolls back
