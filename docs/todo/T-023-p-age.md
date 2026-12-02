---
id: T-023
title: "Generate the age keypair off the host"
status: not_started
priority: P0
produces: []
blocked_by: []
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-023 — Generate the age keypair off the host

## Goal

Backups are encrypted to a key the host never holds.

## Who does it

**Human required**

Creating and holding a private key is human-only.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The keypair was generated off the host.
- [ ] The private key is in the password manager only.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Generate an `age` keypair off the host
