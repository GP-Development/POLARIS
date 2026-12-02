---
id: T-247
title: "Enforce read-only settings for Dispatch"
status: not_started
priority: P1
produces: [polaris/ai/dispatch.py, tests/unit/test_dispatch.py, docs/security/controls.md]
blocked_by: [T-246]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-247 — Enforce read-only settings for Dispatch

## Goal

Dispatch can read the repo but never change it.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Its settings deny edit and write tools; a test pins them.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S3 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: read-only
- Security invariant(s): S3.
