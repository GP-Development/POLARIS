---
id: T-034
title: "Set the cloud security list to allow inbound 22 only"
status: not_started
priority: P0
produces: []
blocked_by: [T-029]
updated: 2026-12-02
roadmap: "M0 — Hardening / Host and users"
---

# T-034 — Set the cloud security list to allow inbound 22 only

## Goal

A second, provider-side layer allows only SSH in.

## Who does it

**Human required**

Provider work lives in the private plan and the owner's cloud account (runbook 'Not in this step').

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] The provider's rules allow inbound 22/tcp only; checked in the console.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: host firewall and cloud security list allow inbound 22 only.
- Security invariant(s): S9.
