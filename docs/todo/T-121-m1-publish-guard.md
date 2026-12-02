---
id: T-121
title: "Refuse to publish without a verification record"
status: not_started
priority: P0
produces: [polaris/github/publish.py, tests/unit/test_publish.py, docs/security/controls.md]
blocked_by: [T-120]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-121 — Refuse to publish without a verification record

## Goal

Nothing reaches GitHub that collect did not verify.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Publish with no record, or a record for another SHA, is refused (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Publish — refuses without a verification record (S4)
- Security invariant(s): S4.
