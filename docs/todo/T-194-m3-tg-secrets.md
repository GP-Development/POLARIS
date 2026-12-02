---
id: T-194
title: "Place the bot token and owner ID on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-191, T-015]
updated: 2026-12-02
roadmap: "M3 — Telegram"
---

# T-194 — Place the bot token and owner ID on the host

## Goal

The poller can run for real.

## Who does it

**Human required**

Anything in `/etc/polaris/secrets/` and instance config is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Token file 0600 `polaris`; owner ID in config.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Long poller (credentials)
- Security invariant(s): S8.
