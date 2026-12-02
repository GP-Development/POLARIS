---
id: T-300
title: "Offer optional cross-compiled Windows builds on Linux"
status: not_started
priority: P3
produces: [templates/managed-repo/.github/workflows/ci.yml]
blocked_by: [T-272]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair / Managed-project CI policy"
---

# T-300 — Offer optional cross-compiled Windows builds on Linux

## Goal

Projects can check Windows builds without a Windows runner.

## Who does it

**Both**

Optional per project; the owner decides per project.

- Claude Code: writes the optional job.
- Owner: decides per project.

## Definition of done

- [ ] An opt-in template job.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Optional per project: cross-compile Windows builds on Linux
