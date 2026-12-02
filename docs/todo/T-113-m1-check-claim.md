---
id: T-113
title: "Add the claim match collect-time check"
status: not_started
priority: P0
produces: [polaris/verify/checks.py, tests/unit/test_verify_claim.py]
blocked_by: [T-111]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-113 — Add the claim match collect-time check

## Goal

A job is rejected unless what `result.json` claims matches the commits.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture that breaks the rule is rejected; a clean fixture passes.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the eight checks: claim match
- Security invariant(s): S4.
