---
id: T-282
title: "Give contents: write only to the publish job"
status: not_started
priority: P1
produces: [templates/managed-repo/.github/workflows/release.yml, tests/unit/test_managed_repo_templates.py]
blocked_by: [T-274]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-282 — Give contents: write only to the publish job

## Goal

Release hardening: only the publish job holds `contents: write`.

## Who does it

**Both**

It is a managed-repo release workflow that the owner installs.

- Claude Code: writes the template rule.
- Owner: installs it.

## Definition of done

- [ ] A fixture violating it fails the template test.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] `docs/security/controls.md` has a row for this control naming S7 and its test.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Release hardening — only the publish job holds `contents: write`
- Security invariant(s): S7.
