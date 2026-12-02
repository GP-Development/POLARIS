---
id: T-131
title: "Write the runbook section to install and run M1 by hand"
status: not_started
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-125, T-126]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Exit test"
---

# T-131 — Write the runbook section to install and run M1 by hand

## Goal

The owner can install the M1 build and run one task by hand.

## Who does it

**Both**

Repo text, but installing on the host is the owner's.

- Claude Code: writes the runbook section.
- Owner: follows it on the host.

## Definition of done

- [ ] The runbook covers install, migrate, config check and `polaris run`.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: A real task becomes a verified PR (setup)
