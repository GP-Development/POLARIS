---
id: T-396
title: "Bring the roadmap into line with ADR 0012 and ADR 0022"
status: not_started
priority: P2
produces: []
blocked_by: []
updated: 2026-12-27
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-396 — Bring the roadmap into line with ADR 0012 and ADR 0022

## Goal

The roadmap stops disagreeing with accepted decisions.

## Who does it

**Both**

The roadmap changes only after the private plan does.

- Claude Code: edits the text in its own PR.
- Owner: updates the private plan first, then sets 'Last reconciled'.

## Definition of done

- [ ] The two M0 lines that name `claude setup-token` name `claude auth login`, as ADR 0022 decides.
- [ ] The host capability section no longer calls ADR 0012 proposed; it is accepted.
- [ ] No heading changes, and the owner updated the private plan first.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- 2026-12-27: found while re-reading the roadmap for T-038. The host-only SSH path is T-394.
