---
id: T-268
title: "Define the CI adapter interface"
status: not_started
priority: P1
produces: [polaris/ci/base.py, tests/unit/test_ci_adapter.py]
blocked_by: [T-267]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-268 — Define the CI adapter interface

## Goal

CI providers are swappable behind six calls.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Protocol with `required_checks`, `status(pr, sha)`, `log_excerpt`, `cancel`, `usage`, `health`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: CI adapter — `required_checks`, `status(pr, sha)`, ...
