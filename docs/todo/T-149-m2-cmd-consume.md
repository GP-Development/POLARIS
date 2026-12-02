---
id: T-149
title: "Make the reconciler the only consumer of commands"
status: not_started
priority: P0
produces: [polaris/core/reconcile.py, tests/integration/test_commands.py]
blocked_by: [T-148, T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-149 — Make the reconciler the only consumer of commands

## Goal

No path but the reconciler acts on a command.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A static test finds no other reader that updates commands.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: only the reconciler consumes them.
