---
id: T-172
title: "Write the self-deploy operations and recovery runbook"
status: not_started
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-171]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-172 — Write the self-deploy operations and recovery runbook

## Goal

The owner can hold, continue, roll back and diagnose a deploy by hand.

## Who does it

**Both**

Repo text that the owner must be able to follow on the host.

- Claude Code: writes it.
- Owner: walks through it once on the host.

## Definition of done

- [ ] The runbook covers hold, continue, manual rollback and a bad-release reset.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Self-deploy (operations)
