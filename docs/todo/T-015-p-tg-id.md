---
id: T-015
title: "Record the owner's numeric Telegram user ID in instance config"
status: done
priority: P0
produces: []
blocked_by: [T-014]
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-015 — Record the owner's numeric Telegram user ID in instance config

## Goal

The poller can drop every update that is not from the owner (S8).

## Who does it

**Human required**

It is identifying data: instance config only, never the repo (S12).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The numeric ID is noted in the private plan, ready for `/etc/polaris/config.toml`.
- [x] It appears nowhere in the repo.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: record the owner's numeric user ID (instance config only)
- Security invariant(s): S8, S12.
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
