---
id: T-316
title: "Merge gate: Require all checks green on that SHA"
status: not_started
priority: P2
produces: [polaris/github/merge.py, tests/unit/test_merge.py]
blocked_by: [T-314]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-316 — Merge gate: Require all checks green on that SHA

## Goal

The merge function requires: all checks green on it.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture violating it gets no merge call.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: merge function: all checks green on it
- Security invariant(s): S5.
