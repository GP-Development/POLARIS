---
id: T-183
title: "Hold and continue a real deploy/system/ release on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-182, T-181]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-183 — Hold and continue a real deploy/system/ release on the host

## Goal

The hold works for real.

## Who does it

**Human required**

Running an exit test on the real host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Release held; applied by hand; continued.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: A release touching `deploy/system/` is held (run)
