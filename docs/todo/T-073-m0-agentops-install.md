---
id: T-073
title: "Install agent-ops root-owned in a root-owned folder"
status: not_started
priority: P0
produces: []
blocked_by: [T-072]
updated: 2026-12-02
roadmap: "M0 — Hardening / Ops agent"
---

# T-073 — Install agent-ops root-owned in a root-owned folder

## Goal

The ops agent cannot change the script it is allowed to run.

## Who does it

**Human required**

Applying a privileged file on the host as root is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `stat` shows root ownership of the file and `/usr/local/lib/agent-ops/`.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: `/usr/local/lib/agent-ops/agent-ops`, root-owned in a root-owned folder
- Security invariant(s): S11.
