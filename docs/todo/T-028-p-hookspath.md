---
id: T-028
title: "Point git at the repo hooks in the owner's clone"
status: done
priority: P0
produces: []
blocked_by: [T-027]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-028 — Point git at the repo hooks in the owner's clone

## Goal

Every local commit runs the identity, roadmap and docsync checks.

## Who does it

**Human required**

It configures the owner's own clone (session-loop 'One-time setup per clone').

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] `git config core.hooksPath` prints `scripts/hooks` in the owner's clone.
- [x] A commit with a denylisted word is blocked (tried once).
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: run `git config core.hooksPath scripts/hooks`.
- Security invariant(s): S12.
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
