---
id: T-169
title: "Switch the release symlink atomically"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/unit/test_deploy.py]
blocked_by: [T-168, T-166]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-169 — Switch the release symlink atomically

## Goal

The live version changes in one atomic step.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `rename` over the symlink; no window with no `current`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: symlink switch
