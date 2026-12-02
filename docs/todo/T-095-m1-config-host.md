---
id: T-095
title: "Write the real config and secret files on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-094, T-093]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-095 — Write the real config and secret files on the host

## Goal

POLARIS on the host has its real settings and secrets in the right files with the right modes.

## Who does it

**Human required**

Anything touching `/etc/polaris/secrets/` and instance values is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `/etc/polaris/config.toml` validates with the model.
- [ ] Each secret file is 0600 `polaris`.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Config (instance values)
- Security invariant(s): S1.
