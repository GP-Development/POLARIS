---
id: T-270
title: "Match CI results by head SHA only"
status: not_started
priority: P1
produces: [polaris/ci/github_actions.py, tests/unit/test_ci_adapter.py, docs/security/controls.md]
blocked_by: [T-269]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-270 — Match CI results by head SHA only

## Goal

A green run on an old commit can never count for a new one.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A result for another SHA is ignored (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: matched by head SHA only.
- Security invariant(s): S7.
