---
id: T-319
title: "Merge gate: Refuse a PR with an open critical or high finding"
status: not_started
priority: P2
produces: [polaris/github/merge.py, tests/unit/test_merge.py]
blocked_by: [T-314]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-319 — Merge gate: Refuse a PR with an open critical or high finding

## Goal

The merge function requires: no open critical/high finding.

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

- Roadmap line covered: merge function: no open critical/high finding
- Security invariant(s): S5.
