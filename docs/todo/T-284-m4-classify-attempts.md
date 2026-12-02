---
id: T-284
title: "Trigger repair only for code failures; infra never consumes attempts"
status: not_started
priority: P1
produces: [polaris/core/repair.py, tests/unit/test_repair.py]
blocked_by: [T-283]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-284 — Trigger repair only for code failures; infra never consumes attempts

## Goal

Outages do not burn repair attempts.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] An infra failure leaves attempts unchanged.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: only `code` triggers repair; infra never consumes attempts.
