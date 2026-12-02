---
id: T-037
title: "Write the interim update cadence into the runbook"
status: not_started
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-036]
updated: 2026-12-02
roadmap: "M0 — Hardening / Host and users"
---

# T-037 — Write the interim update cadence into the runbook

## Goal

Until idle-gated updates exist, the host is patched on a fixed, written cadence.

## Who does it

**Both**

The runbook text is repo work; keeping the cadence is the owner's on the host.

- Claude Code: writes the cadence into runbook Step 4.
- Owner: patches on that cadence.

## Definition of done

- [ ] Runbook Step 4 says: by-hand updates weekly, and the same day for a critical CVE, never while a job runs.
- [ ] The owner follows it.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Automatic security updates (interim, per ADR 0004 and Q1)
- Owner decision 2026-12-02: interim policy is weekly by-hand updates plus same-day for critical CVEs (plan question Q1).
