---
id: T-391
title: "Restrict the ops-agent shell and outbound network"
status: not_started
priority: P1
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Ops agent"
---

# T-391 — Restrict the ops-agent shell and outbound network

## Goal

`ops-agent` can do its work without a general shell or open outbound network, or the owner
has decided in writing that it keeps them.

## Who does it

**Both**

A choice about the owner's host, and privileged `deploy/system/` files the owner installs.

- Claude Code: proposes options in an ADR, then writes files and tests.
- Owner: chooses, accepts the ADR and applies the files on the host.

## Definition of done

- [ ] An accepted ADR says what `ops-agent` may run unprivileged and which hosts it may reach.
- [ ] The control has a test and a row in `docs/security/controls.md`.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Found while doing T-071 (ADR 0023). The nftables rule covers only `claude-svc`
  (ADR 0003), and `ops-agent` has a login shell (ADR 0002). `sudoers` limits only what
  runs as root.
- Security invariant(s): S11, S2 (in spirit: S2 names the coding agent).
