---
id: T-161
title: "Verify the release's PR was merged with the owner's approval"
status: not_started
priority: P0
produces: [polaris/deploy/gates.py, tests/unit/test_deploy_gates.py, docs/security/controls.md]
blocked_by: [T-159]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-161 — Verify the release's PR was merged with the owner's approval

## Goal

Self-deploy refuses a release unless: merged PR approved by the owner (or merged by the owner via bypass).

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

- Roadmap line covered: merged PR approved by the owner (or merged by the owner via bypass)
- Security invariant(s): S5.
