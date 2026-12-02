---
id: T-302
title: "Cache toolchains, registries and build outputs keyed on the lockfile"
status: not_started
priority: P1
produces: [templates/managed-repo/.github/workflows/ci.yml]
blocked_by: [T-272]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair / Managed-project CI policy"
---

# T-302 — Cache toolchains, registries and build outputs keyed on the lockfile

## Goal

CI is fast and repeatable.

## Who does it

**Both**

A managed-repo workflow the owner installs.

- Claude Code: writes it.
- Owner: installs it.

## Definition of done

- [ ] Cache keys include the lockfile hash.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Cache toolchains, dependency registries and build outputs keyed on the lockfile.
