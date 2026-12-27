---
id: T-042
title: "Create the POLARIS users and groups on the host"
status: done
priority: P0
produces: []
blocked_by: [T-041, T-029]
updated: 2026-12-27
roadmap: "M0 — Hardening / Host and users"
---

# T-042 — Create the POLARIS users and groups on the host

## Goal

Each part of POLARIS runs as its own user, so file modes can keep the agent away from secrets.

## Who does it

**Human required**

Applying anything in `deploy/system/` to a host is the owner's, by hand, as admin (CLAUDE.md section 2).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The runbook step's Verify output matches its Expected output on the host.
- [x] The date applied is noted here (no host names or IPs).
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Users: `polaris`, `claude-svc` (nologin), `ops-agent`, `polaris-proxy` (nologin); groups ...
- Security invariant(s): S1.
- 2026-12-24: the owner reported that the step's Verify output matched its Expected output on the host. Claude Code did not see the host. The date applied was not given, so that box is open.
- 2026-12-27: date applied 2026-12-23, taken from the timestamp of the installed file or folder, which the owner read on the host. A later reinstall would move it.
