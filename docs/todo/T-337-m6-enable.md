---
id: T-337
title: "Turn on auto-merge for the first managed repo"
status: not_started
priority: P2
produces: []
blocked_by: [T-332, T-334, T-335, T-336]
updated: 2026-12-02
roadmap: "M6 — Auto-merge (first managed repo)"
---

# T-337 — Turn on auto-merge for the first managed repo

## Goal

Auto-merge starts on one repo.

## Who does it

**Human required**

Setting `merge_enabled` in instance config is the owner's decision.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `merge_enabled = true` for exactly one repo in the host config.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: M6 — Auto-merge (first managed repo) (implied)
