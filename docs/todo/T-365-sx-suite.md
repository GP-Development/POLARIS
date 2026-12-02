---
id: T-365
title: "Build the post-deploy invariant suite runner"
status: not_started
priority: P0
produces: [tests/invariants/run_all.py, docs/runbook.md]
blocked_by: [T-170, T-077]
updated: 2026-12-02
roadmap: "Security test matrix"
---

# T-365 — Build the post-deploy invariant suite runner

## Goal

All automated invariants rerun after every deploy.

## Who does it

**Both**

It runs on the host after every deploy.

- Claude Code: writes the runner.
- Owner: checks it runs on the host.

## Definition of done

- [ ] Self-deploy calls it after the health check.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: All twelve invariants are automated by M3 and rerun after every deploy
