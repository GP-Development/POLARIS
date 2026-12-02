---
id: T-232
title: "Place the OpenRouter role keys on the host"
status: not_started
priority: P1
produces: []
blocked_by: [T-229, T-018]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-232 — Place the OpenRouter role keys on the host

## Goal

The PM layer can call models.

## Who does it

**Human required**

Anything in `/etc/polaris/secrets/` is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] Each key file is 0600 `polaris`.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Model client wrapper (keys)
