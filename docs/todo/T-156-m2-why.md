---
id: T-156
title: "Build polaris why TASK-n"
status: not_started
priority: P0
produces: [polaris/cli.py, polaris/core/why.py, tests/unit/test_why.py]
blocked_by: [T-144]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-156 — Build polaris why TASK-n

## Goal

The owner sees state, since, owner, waiting on, next check, deadline and the last three events.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Output for a fixture task shows each field.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `polaris why TASK-n` — state, since, owner, ...
