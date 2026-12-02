---
id: T-279
title: "Write only allowlisted runner labels"
status: not_started
priority: P1
produces: [polaris/ci/runners.py, tests/unit/test_runners.py, docs/security/controls.md]
blocked_by: [T-277]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-279 — Write only allowlisted runner labels

## Goal

A bad value can never point a workflow at an arbitrary runner.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A non-allowlisted label is refused.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: writing only allowlisted labels.
- Security invariant(s): S7.
