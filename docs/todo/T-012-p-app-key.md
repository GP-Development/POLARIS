---
id: T-012
title: "Put the GitHub App private key in the password manager only"
status: done
priority: P0
produces: []
blocked_by: [T-010]
updated: 2026-12-03
roadmap: "Stage P — Prepare (no code)"
---

# T-012 — Put the GitHub App private key in the password manager only

## Goal

The App key has exactly one home off the host and is never pasted anywhere else.

## Who does it

**Human required**

Creating or holding credentials is human-only.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The key is in the password manager.
- [x] No copy is left in Downloads, shell history or chat.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Private key goes straight into the password manager.
- Security invariant(s): S1.
- Owner reported done on 2026-12-03 (not verified by Claude): the private key is stored in the password manager only, as a secure note and not a file attachment. The downloaded file was deleted and the owner found no stray copies.
