---
id: T-070
title: "Record merge_mode for each managed repo in instance config"
status: not_started
priority: P0
produces: []
blocked_by: [T-069]
updated: 2026-12-02
roadmap: "M0 — Hardening / GitHub and repo controls (in each managed repo)"
---

# T-070 — Record merge_mode for each managed repo in instance config

## Goal

POLARIS knows how each real repo may be merged.

## Who does it

**Human required**

Instance values belong in `/etc/polaris/config.toml` on the host, never in the repo (CLAUDE.md section 2).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The host config has a `merge_mode` for every managed repo.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: `merge_mode` recorded per repo in instance config (`api` on GitHub Free, `github-auto-merge` on Pro).
