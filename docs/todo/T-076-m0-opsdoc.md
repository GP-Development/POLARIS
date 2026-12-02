---
id: T-076
title: "Write the snippet-message format in docs/ops-agent.md"
status: not_started
priority: P0
produces: [docs/ops-agent.md, tests/unit/test_runbook_structure.py]
blocked_by: [T-071]
updated: 2026-12-02
roadmap: "M0 — Hardening / Ops agent"
---

# T-076 — Write the snippet-message format in docs/ops-agent.md

## Goal

Every ops-agent message tells the owner what, why, the exact commands and how to undo.

## Who does it

**AI only**

A doc in a PR; a structure test can prove each message has what, why, commands and undo.

## Definition of done

- [ ] `docs/ops-agent.md` defines the format with one example per verb.
- [ ] A test checks the four headings.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Snippet-message format (what, why, commands, undo) in `docs/ops-agent.md`.
