---
id: T-085
title: "Record the M0 exit-test results in the controls register"
status: not_started
priority: P0
produces: [docs/security/controls.md]
blocked_by: [T-084]
updated: 2026-12-02
roadmap: "M0 — Hardening / Exit test"
---

# T-085 — Record the M0 exit-test results in the controls register

## Goal

The register stops saying 'not yet proven' for S1, S2, S7, S9 and S11.

## Who does it

**Both**

The register edit is repo work; the results come from the owner's run.

- Claude Code: updates the register from the owner's results.
- Owner: supplies the results and reviews the change.

## Definition of done

- [ ] Each row says 'proven at M0 exit test' with the date.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: M0 Exit test (record)
