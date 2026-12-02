---
id: T-120
title: "Write a verification record when all eight checks pass"
status: not_started
priority: P0
produces: [polaris/verify/record.py, tests/unit/test_verify_record.py]
blocked_by: [T-112, T-113, T-114, T-115, T-116, T-117, T-118, T-119]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-120 — Write a verification record when all eight checks pass

## Goal

Publish has one record to check, tied to the exact head SHA.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The record names the job, the head SHA and each check's result.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: then the eight checks (verification record)
- Security invariant(s): S4.
