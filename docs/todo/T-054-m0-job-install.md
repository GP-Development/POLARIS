---
id: T-054
title: "Install the job unit on the host"
status: done
priority: P0
produces: []
blocked_by: [T-053]
updated: 2026-12-24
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

- [x] `systemctl cat polaris-job@test` shows the reviewed file.
- [x] Verify output noted here.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: `polaris-job@.service` (install)
- 2026-12-24: the owner reported that the step's Verify output matched its Expected output on the host. Claude Code did not see the host.
