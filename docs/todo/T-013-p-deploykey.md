---
id: T-013
title: "Create a read-only deploy key for the POLARIS repo"
status: done
priority: P0
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-013 — Create a read-only deploy key for the POLARIS repo

## Goal

Self-deploy (M2) can fetch the POLARIS repo and nothing else, and can never push.

## Who does it

**Human required**

Creating a credential and configuring a GitHub repo are the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The deploy key is read-only ('Allow write access' unchecked).
- [x] The private half is in the password manager.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Create a read-only deploy key for the POLARIS repo (used from M2).
- Security invariant(s): S5.
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
