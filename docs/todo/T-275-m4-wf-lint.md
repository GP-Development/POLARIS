---
id: T-275
title: "Lint managed-repo workflows for read-only contents, SHA pins, cancel-superseded and no secrets"
status: not_started
priority: P1
produces: [tests/unit/test_managed_repo_templates.py, docs/security/controls.md]
blocked_by: [T-274]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-275 — Lint managed-repo workflows for read-only contents, SHA pins, cancel-superseded and no secrets

## Goal

No managed-repo workflow can drift from the rules.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] The test fails on `contents: write`, an unpinned action, no concurrency cancel, or any `secrets.` use.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: All: `contents: read`, actions pinned by SHA, cancel superseded runs, no secrets.
- Security invariant(s): S7.
