---
id: T-177
title: "Write the restore procedure in the runbook"
status: not_started
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-175]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-177 — Write the restore procedure in the runbook

## Goal

The owner can rebuild POLARIS from a backup on a fresh VM.

## Who does it

**Both**

Repo text the owner must follow on a fresh VM.

- Claude Code: writes it.
- Owner: uses it in the drill.

## Definition of done

- [ ] The runbook covers decrypting off-host, restoring the database and config, and verifying.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: restore drill on a fresh VM (procedure)
