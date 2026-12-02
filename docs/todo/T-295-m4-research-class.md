---
id: T-295
title: "Set the research data class from the deny test"
status: not_started
priority: P1
produces: [config.example.toml]
blocked_by: [T-294]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-295 — Set the research data class from the deny test

## Goal

Research calls run with a known data policy.

## Who does it

**Both**

The class is the owner's decision; Claude Code adds the config key.

- Claude Code: adds the config key.
- Owner: chooses the class.

## Definition of done

- [ ] The class is set in config and documented.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: sets the research data class.
