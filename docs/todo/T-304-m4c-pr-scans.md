---
id: T-304
title: "Run dependency and secret scans on every PR"
status: not_started
priority: P1
produces: [templates/managed-repo/.github/workflows/ci.yml, tests/unit/test_managed_repo_templates.py]
blocked_by: [T-272]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair / Managed-project CI policy"
---

# T-304 — Run dependency and secret scans on every PR

## Goal

Managed repos get: dependency and secret scans.

## Who does it

**Both**

A managed-repo workflow the owner installs.

- Claude Code: writes the job.
- Owner: installs it.

## Definition of done

- [ ] The template test checks the job exists with the right trigger.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Per PR / Nightly: dependency and secret scans
