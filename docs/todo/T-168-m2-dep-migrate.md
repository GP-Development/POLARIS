---
id: T-168
title: "Run polaris migrate as polaris_migrator during deploy"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/integration/test_deploy.py]
blocked_by: [T-167, T-091]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-168 — Run polaris migrate as polaris_migrator during deploy

## Goal

Schema changes run with DDL rights only during deploy.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The migrate step uses the migrator role (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `polaris migrate` as `polaris_migrator`
