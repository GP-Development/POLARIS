---
id: T-136
title: "Test that the pre-commit hook blocks a planted email (S12)"
status: not_started
priority: P0
produces: [tests/unit/test_precommit_hook.py, docs/security/controls.md]
blocked_by: [T-002]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Exit test"
---

# T-136 — Test that the pre-commit hook blocks a planted email (S12)

## Goal

The existing identity hook has an automated test, not only a manual one.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] In a temp repo with a fixture denylist, a commit with the planted value fails.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S12 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: local commit blocked by the hook.
- Security invariant(s): S12.
