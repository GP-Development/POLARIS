---
id: T-024
title: "Place only the age public key on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-023]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-024 — Place only the age public key on the host

## Goal

The host can encrypt backups but never decrypt them.

## Who does it

**Human required**

Writing to the host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Only the public key is on the host; no private key file exists there.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: only the public key goes on the host.
- 2026-12-24: deferred by the owner with the backup bucket (ADR 0021). Needed before the M2 backup work (T-174).
