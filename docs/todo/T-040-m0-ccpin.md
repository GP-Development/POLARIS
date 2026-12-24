---
id: T-040
title: "Pin Claude Code on the host and document the owner's update step"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Host and users"
---

# T-040 — Pin Claude Code on the host and document the owner's update step

## Goal

The agent CLI on the host changes only when the owner chooses.

## Who does it

**Both**

Roadmap: 'Claude Code pinned and updated by the owner'. Installing software on the host is the owner's.

- Claude Code: writes the runbook step.
- Owner: installs and later updates the pinned version.

## Definition of done

- [x] The runbook says how to install a pinned version and how to update it by hand.
- [x] The owner has installed the pinned version.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Claude Code pinned and updated by the owner.
- Owner ruling, 2026-12-24: start before the Stage P sign-off (T-029), so it no longer blocks this task (ADR 0020).
- 2026-12-24: the owner ran runbook step 15 on the host and reported that Verify matched Expected output. The version number is not recorded here; `rpm -q claude-code` on the host shows it.
- Not exercised: updating or downgrading the package.
