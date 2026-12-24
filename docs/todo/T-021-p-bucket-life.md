---
id: T-021
title: "Add the 14-daily and 8-weekly lifecycle rule to the backup bucket"
status: not_started
priority: P0
produces: []
blocked_by: [T-020]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-021 — Add the 14-daily and 8-weekly lifecycle rule to the backup bucket

## Goal

Old backups expire on a known schedule without the host being able to delete them.

## Who does it

**Human required**

A cloud account setting.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The lifecycle rule keeps 14 daily and 8 weekly backups.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: with a lifecycle rule (14 daily, 8 weekly)
- 2026-12-24: deferred by the owner (no routine backups for now; ADR 0021). Still wanted before the M2 backup work (T-175).
