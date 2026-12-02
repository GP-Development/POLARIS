---
id: T-340
title: "Add the pc-bench criterion type"
status: not_started
priority: P3
produces: [polaris/verify/criteria.py, tests/unit/test_criteria.py]
blocked_by: [T-339]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-340 — Add the pc-bench criterion type

## Goal

A task can require a benchmark on the owner's machine.

## Who does it

**Both**

The name suggests the owner's own PC, which only the owner can run on.

- Claude Code: writes the criterion.
- Owner: runs the PC benchmark.

## Definition of done

- [ ] A fixture with a `pc-bench` criterion is checked.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `pc-bench` criterion type
- Open question (Q6, accepted as open on 2026-12-02): the roadmap does not define what `pc-bench` means (a benchmark on the owner's own PC?) or how its result gets back. The session that builds this must ask the owner first and must not guess.
