---
id: T-022
title: "Give the host a create-only policy on the backup bucket"
status: not_started
priority: P0
produces: []
blocked_by: [T-020]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-022 — Give the host a create-only policy on the backup bucket

## Goal

A compromised host can add backups but cannot read or delete them.

## Who does it

**Human required**

Cloud IAM and a credential.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The host's credential can create objects.
- [ ] A read and a delete with it are refused (tested once, result noted).
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: a policy that lets the host only create objects (no read, no delete).
- 2026-12-24: deferred by the owner (no routine backups for now; ADR 0021). Still wanted before the M2 backup work (T-175).
