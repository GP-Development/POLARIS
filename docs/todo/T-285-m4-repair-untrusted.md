---
id: T-285
title: "Mark CI excerpts and findings as untrusted in repair jobs"
status: not_started
priority: P1
produces: [polaris/core/repair.py, tests/unit/test_repair.py, docs/security/controls.md]
blocked_by: [T-284]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-285 — Mark CI excerpts and findings as untrusted in repair jobs

## Goal

Text from CI logs cannot steer the agent as instructions.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Repair `in/` wraps excerpts in an untrusted-data envelope (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Repair jobs — excerpt and findings marked untrusted
- Security invariant(s): S4.
