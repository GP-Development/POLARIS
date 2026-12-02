---
id: T-299
title: "Run Windows jobs only after merge and nightly"
status: not_started
priority: P1
produces: [templates/managed-repo/.github/workflows/ci.yml, tests/unit/test_managed_repo_templates.py]
blocked_by: [T-272]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair / Managed-project CI policy"
---

# T-299 — Run Windows jobs only after merge and nightly

## Goal

PR pushes never spend Windows minutes.

## Who does it

**Both**

A managed-repo workflow the owner installs.

- Claude Code: writes the rule.
- Owner: installs it.

## Definition of done

- [ ] The template test fails if a Windows job runs on `pull_request`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Windows jobs run only after merge and nightly, never on PR pushes.
