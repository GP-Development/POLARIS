---
id: T-328
title: "Explain and fix every shadow-mode mismatch"
status: not_started
priority: P2
produces: [polaris/core/policy.py]
blocked_by: [T-327]
updated: 2026-12-02
roadmap: "M5 — Shadow mode (2 weeks)"
---

# T-328 — Explain and fix every shadow-mode mismatch

## Goal

No mismatch is left unexplained.

## Who does it

**Both**

Claude Code fixes the causes; only the owner can say whether each explanation is right.

- Claude Code: investigates and fixes.
- Owner: accepts each explanation.

## Definition of done

- [ ] Each mismatch has an explanation and a fix or a recorded decision.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: every mismatch explained and fixed.
