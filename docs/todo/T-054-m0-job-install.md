---
id: T-054
title: "Install the job unit on the host"
status: not_started
priority: P0
produces: []
blocked_by: [T-053]
updated: 2026-12-02
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-054 — Install the job unit on the host

## Goal

The host can run sandboxed agent jobs.

## Who does it

**Human required**

Applying `deploy/system/` to a host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `systemctl cat polaris-job@test` shows the reviewed file.
- [ ] Verify output noted here.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: `polaris-job@.service` (install)
