---
id: T-166
title: "Install each release into its own dir with a hash-checked install"
status: not_started
priority: P0
produces: [polaris/deploy/run.py, tests/integration/test_deploy.py]
blocked_by: [T-165, T-003]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-166 — Install each release into its own dir with a hash-checked install

## Goal

A release is installed side by side and refuses unhashed packages.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] A tampered wheel hash fails the install (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: release dir, hash-checked install
