---
id: T-173
title: "Refuse to start when the schema version is out of range"
status: not_started
priority: P0
produces: [polaris/core/startup.py, tests/integration/test_startup.py]
blocked_by: [T-091]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-173 — Refuse to start when the schema version is out of range

## Goal

Old code never runs on a new schema or the reverse.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Out-of-range schema version → exit with a clear message.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Startup guard — refuse to start if the schema version is outside the code's range.
