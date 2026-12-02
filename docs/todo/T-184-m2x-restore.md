---
id: T-184
title: "Pass the restore drill on a fresh VM"
status: not_started
priority: P0
produces: []
blocked_by: [T-177, T-176]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy / Exit test"
---

# T-184 — Pass the restore drill on a fresh VM

## Goal

Backups are proven restorable.

## Who does it

**Human required**

A fresh VM, the age private key and the cloud account are the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] A fresh VM restored from last night's backup passes `polaris why`.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Restore drill passes.
