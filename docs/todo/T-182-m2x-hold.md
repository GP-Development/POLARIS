---
id: T-182
title: "Test that a release touching deploy/system/ is held until deploy-continue"
status: not_started
priority: P0
produces: [tests/integration/test_self_deploy.py]
blocked_by: [T-164]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-182 — Test that a release touching deploy/system/ is held until deploy-continue

## Goal

The hold is proven automatically.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fixture release waits until a `deploy-continue` command.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: A release touching `deploy/system/` is held until `deploy-continue`.
