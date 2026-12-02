---
id: T-326
title: "Add an external review service as a non-gating comparison"
status: not_started
priority: P3
produces: [polaris/ai/external_review.py, tests/unit/test_external_review.py]
blocked_by: [T-325]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-326 — Add an external review service as a non-gating comparison

## Goal

A second opinion is visible but never gates a merge.

## Who does it

**Both**

Needs a third-party account and key that only the owner holds.

- Claude Code: writes the integration.
- Owner: creates the account and key.

## Definition of done

- [ ] Its output never affects the merge decision (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Optional: an external review service as a non-gating comparison
