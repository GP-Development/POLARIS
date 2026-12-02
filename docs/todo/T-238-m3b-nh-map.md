---
id: T-238
title: "Map every NEEDS_HUMAN reason code to its decision class"
status: not_started
priority: P1
produces: [polaris/core/needs_human.py, tests/unit/test_needs_human.py]
blocked_by: [T-189]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-238 — Map every NEEDS_HUMAN reason code to its decision class

## Goal

Every reason code is a standing rule, on the PM authority list, or always-owner.

## Who does it

**Both**

Which codes the PM may decide is the owner's judgement; the table and test are repo work.

- Claude Code: drafts the mapping.
- Owner: decides each code's class.

## Definition of done

- [ ] The table covers every code in the transition table.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: NEEDS_HUMAN classes — every reason code mapped ...
