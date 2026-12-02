---
id: T-075
title: "Install the ops-agent sudoers file on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-074, T-073]
updated: 2026-12-02
roadmap: "M0 — Hardening / Ops agent"
---

# T-075 — Install the ops-agent sudoers file on the host

## Goal

S11 holds on the host.

## Who does it

**Human required**

Applying `deploy/system/` is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `sudo -l` as `ops-agent` lists only the nine verbs.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Sudoers (install)
- Security invariant(s): S11.
