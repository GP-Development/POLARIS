---
id: T-033
title: "Apply the inbound-22-only host firewall"
status: not_started
priority: P0
produces: []
blocked_by: [T-032, T-029]
updated: 2026-12-02
roadmap: "M0 — Hardening / Host and users"
---

# T-033 — Apply the inbound-22-only host firewall

## Goal

The host accepts inbound connections on port 22 only.

## Who does it

**Human required**

Applying anything in `deploy/system/` to a host is the owner's, by hand, as admin (CLAUDE.md section 2).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The runbook step's Verify output matches its Expected output on the host.
- [ ] The date applied is noted here (no host names or IPs).
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: host firewall ... allow inbound 22 only
- Security invariant(s): S9.
