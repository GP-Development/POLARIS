---
id: T-148
title: "Make CLI verbs insert into commands"
status: not_started
priority: P0
produces: [polaris/cli.py, tests/integration/test_commands.py]
blocked_by: [T-141]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-148 — Make CLI verbs insert into commands

## Goal

Every human or system request is a queued row, not a direct action.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Each CLI verb writes one commands row and returns.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Commands inbox — CLI verbs insert into `commands`
