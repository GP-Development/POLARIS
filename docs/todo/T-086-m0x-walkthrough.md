---
id: T-086
title: "Walk through the M0 controls live"
status: not_started
priority: P0
produces: []
blocked_by: [T-084]
updated: 2026-12-02
roadmap: "M0 — Hardening / Exit test"
---

# T-086 — Walk through the M0 controls live

## Goal

In place of a task trace at M0, the owner sees each control block what it should and understands why.

## Who does it

**Both**

The owner runs the tests on the real host; Claude Code explains each control.

- Claude Code: explains each control and where it is enforced.
- Owner: runs each test live and confirms the block.

## Definition of done

- [ ] The owner ran the S1, S2, S6, S7, S9 and S11 tests and confirmed each one blocks what it should.
- [ ] Claude Code explained each control, pointing to the file and line that enforces it.
- [ ] Anything unclear is filed as a defect TODO.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: (owner decision Q8: M0 gate in place of a trace)
- Owner decision 2026-12-02: the M0 gate is a live control walk-through of S1, S2, S6, S7, S9 and S11 (Q8). S6 is run with the `policy.yml` protected-paths rule in a managed repo.
