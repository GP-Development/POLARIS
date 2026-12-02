---
id: T-273
title: "Write the managed-repo export.yml on merge and nightly"
status: not_started
priority: P1
produces: [templates/managed-repo/.github/workflows/export.yml, tests/unit/test_managed_repo_templates.py]
blocked_by: [T-274]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-273 — Write the managed-repo export.yml on merge and nightly

## Goal

Managed repos run `export.yml` on merge and nightly.

## Who does it

**Both**

Managed-repo workflows are CI changes that need an ADR the owner accepts, and the owner installs them.

- Claude Code: writes the template.
- Owner: installs it in each managed repo.

## Definition of done

- [ ] The template passes the workflow lint test.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Managed-repo workflows — `export.yml` on merge and nightly
- Security invariant(s): S7.
- Open question (Q6, accepted as open on 2026-12-02): the roadmap does not define what `export.yml` exports, where to, or with what permissions. The session that builds this must ask the owner first and must not guess.
