---
id: T-160
title: "Verify a release is a fast-forward"
status: not_started
priority: P0
produces: [polaris/deploy/gates.py, tests/unit/test_deploy_gates.py, docs/security/controls.md]
blocked_by: [T-159]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-160 — Verify a release is a fast-forward

## Goal

Self-deploy refuses a release unless: verify fast-forward.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A fixture failing the rule is refused; a passing one continues.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S5 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: verify fast-forward
- Security invariant(s): S5.
