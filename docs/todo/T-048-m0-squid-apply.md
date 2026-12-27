---
id: T-048
title: "Install the Squid egress proxy on the host"
status: done
priority: P0
produces: []
blocked_by: [T-047, T-029]
updated: 2026-12-27
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-048 — Install the Squid egress proxy on the host

## Goal

The agent's only way out is a proxy that allows three model-API domains on 443.

## Who does it

**Human required**

Applying anything in `deploy/system/` to a host is the owner's, by hand, as admin (CLAUDE.md section 2).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] The runbook step's Verify output matches its Expected output on the host.
- [x] The date applied is noted here (no host names or IPs).
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Squid as `polaris-proxy` on 127.0.0.1:3128: CONNECT to port 443 only; `dstdomain` allowlist = ...
- Security invariant(s): S2.
- 2026-12-24: the owner reported that the step's Verify output matched its Expected output on the host. Claude Code did not see the host. The date applied was not given, so that box is open.
- 2026-12-27: date applied 2026-12-24, taken from the timestamp of the installed file or folder, which the owner read on the host. A later reinstall would move it. It is likely the reinstall after the step 8 fix (T-386).
