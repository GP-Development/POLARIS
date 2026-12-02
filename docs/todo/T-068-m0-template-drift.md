---
id: T-068
title: "Check managed-repo copies for drift from the templates"
status: not_started
priority: P2
produces: [polaris/github/drift.py, tests/unit/test_template_drift.py]
blocked_by: [T-067, T-097]
updated: 2026-12-02
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-068 — Check managed-repo copies for drift from the templates

## Goal

A managed repo whose CODEOWNERS or workflows no longer match `templates/managed-repo/` is reported to the owner.

## Who does it

**Both**

Reading managed repos needs the App token, and deciding which copy is right is the owner's.

- Claude Code: writes the check.
- Owner: decides how to fix each drift.

## Definition of done

- [ ] A fixture repo with an edited copy is reported; an identical copy is not.
- [ ] The report never changes the managed repo.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S6, S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (owner decision Q2: template drift check)
- Security invariant(s): S6, S7.
- Owner decision 2026-12-02: add a later (P2) drift check comparing managed-repo copies against the templates (Q2).
