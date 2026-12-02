---
id: T-016
title: "Disable group joins for the Telegram bot"
status: not_started
priority: P0
produces: []
blocked_by: [T-014]
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-016 — Disable group joins for the Telegram bot

## Goal

Nobody can add the bot to a group where others could talk to it.

## Who does it

**Human required**

A setting on a third-party account.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] BotFather shows group joins disabled.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: disable group joins.
- Security invariant(s): S8.
