---
id: T-073
title: "Install agent-ops root-owned in a root-owned folder"
status: done
priority: P0
produces: []
blocked_by: [T-072]
updated: 2026-12-24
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

- [x] `stat` shows root ownership of the file and `/usr/local/lib/agent-ops/`.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: `/usr/local/lib/agent-ops/agent-ops`, root-owned in a root-owned folder
- Security invariant(s): S11.
- 2026-12-24 (owner's report, recorded by Claude Code at the owner's request): runbook step 17 run.
  `stat` showed `755 root:root` for `/usr/local/lib/agent-ops/` and the script, and `ops-agent`
  could not write the script. The other step 17 lines matched Expected output. Retention set to
  30 days. Of the verbs, only `status` and `deploy-status` were run.
