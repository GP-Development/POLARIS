---
id: T-294
title: "Send one research request with data_collection deny"
status: not_started
priority: P1
produces: [scripts/deny_test.py]
blocked_by: [T-230, T-232]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-294 — Send one research request with data_collection deny

## Goal

The deny policy is shown to work before research data is classed.

## Who does it

**Both**

It calls a real API with a real key, and reading the provider's response is the owner's judgement.

- Claude Code: writes the script.
- Owner: runs it and reads the result.

## Definition of done

- [ ] The request succeeds or is refused as expected; result noted.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Deny test — one research request with `data_collection: deny`
