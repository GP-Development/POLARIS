---
id: T-256
title: "Define the PM authority list for ADR approval"
status: not_started
priority: P1
produces: [docs/adr/README.md]
blocked_by: [T-238]
updated: 2026-12-02
roadmap: "M3b — PM layer / Dispatch and paused jobs"
---

# T-256 — Define the PM authority list for ADR approval

## Goal

It is written down which ADRs the PM may approve.

## Who does it

**Both**

What the PM may approve is the owner's decision; Claude Code drafts it as an ADR.

- Claude Code: drafts the ADR.
- Owner: decides and accepts it.

## Definition of done

- [ ] An accepted ADR lists the authority list and the always-owner line.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: PM decision records — the PM may approve ADRs on its authority list
