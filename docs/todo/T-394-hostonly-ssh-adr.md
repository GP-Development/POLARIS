---
id: T-394
title: "Decide by ADR whether a host-only network is an allowed SSH path"
status: not_started
priority: P2
produces: []
blocked_by: []
updated: 2026-12-27
roadmap: "Host capability model (amendment A1, 2026-12-17) / Inbound access per profile"
---

# T-394 — Decide by ADR whether a host-only network is an allowed SSH path

## Goal

The roadmap either allows SSH over a hypervisor host-only network, or says why not, so the reference plan and an instance that uses one no longer disagree.

## Who does it

**Both**

- Claude Code: drafts the ADR and, if accepted, the roadmap and runbook text.
- Owner: rules on the ADR and updates the private plan first.

## Definition of done

- [ ] An ADR says whether a host-only network is an allowed SSH path for outbound-only profiles, and what must hold for it (never bridged or shared, key-only SSH).
- [ ] The owner has accepted or rejected the ADR.
- [ ] If accepted, the roadmap's inbound-access text and its S9 check parts match it, and the private plan was updated first.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes
- 2026-12-27: added at the owner's request. Security: invariant S9. The change must stay generic (no instance details).
