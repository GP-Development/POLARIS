---
id: T-020
title: "Create the backup object-storage bucket"
status: not_started
priority: P0
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-020 — Create the backup object-storage bucket

## Goal

Backups have somewhere to go that is not the host.

## Who does it

**Human required**

Third-party (cloud) account setup.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The bucket exists; its name is in the private plan only.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create an object-storage bucket for backups
- 2026-12-24: deferred by the owner (no routine backups for now; ADR 0021). Still wanted before the M2 backup work (T-175).
