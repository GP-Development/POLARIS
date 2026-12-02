---
id: T-181
title: "Deploy a real test release and a broken one on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-180, T-172]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-181 — Deploy a real test release and a broken one on the host

## Goal

Self-deploy works for real.

## Who does it

**Human required**

Running an exit test on the real host, with a real merge, is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Good release deployed; broken release rolled back and marked bad.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: A test release ... (run)
