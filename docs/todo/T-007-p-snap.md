---
id: T-007
title: "Take the clean-boot snapshot of the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-006]
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-007 — Take the clean-boot snapshot of the host

## Goal

A known-good rollback point exists before any hardening change.

## Who does it

**Human required**

It needs the owner's cloud account and the host; the roadmap puts it in Stage P (no code).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] A snapshot of the clean boot disk exists and its restore path is known.
- [ ] The date it was taken is noted here (no resource IDs).
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Snapshot the clean host boot volume as the rollback point before hardening.
