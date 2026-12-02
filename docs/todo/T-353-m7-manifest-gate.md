---
id: T-353
title: "Reject manifest changes at collect without an approved research record"
status: not_started
priority: P2
produces: [polaris/verify/checks.py, tests/unit/test_verify_manifest.py, docs/security/controls.md]
blocked_by: [T-351, T-120]
updated: 2026-12-02
roadmap: "M7 — Planning, feedback and second project"
---

# T-353 — Reject manifest changes at collect without an approved research record

## Goal

No dependency enters a managed repo without approved research.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A manifest change with no approved record is rejected.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S4 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: collect-time rejection of manifest changes without an approved record.
- Security invariant(s): S4.
