---
id: T-338
title: "Add Tier B CPU benchmarks once stable"
status: not_started
priority: P3
produces: [templates/managed-repo/.github/workflows/ci.yml]
blocked_by: [T-341]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-338 — Add Tier B CPU benchmarks once stable

## Goal

Performance regressions are caught.

## Who does it

**Both**

Benchmarks run on managed-repo runners and the owner judges 'once stable'.

- Claude Code: writes the benchmark job.
- Owner: decides when it is stable.

## Definition of done

- [ ] Benchmarks run and results are stored.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Once stable: Tier B CPU benchmarks
- Open question (Q6, accepted as open on 2026-12-02): the roadmap does not define what 'Tier B' (or Tier A) means. The session that builds this must ask the owner first and must not guess.
