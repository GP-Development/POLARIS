---
id: T-057
title: "Install the polkit rule and check its SELinux context"
status: done
priority: P0
produces: []
blocked_by: [T-055]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-057 — Install the polkit rule and check its SELinux context

## Goal

The rule is loaded and labelled correctly.

## Who does it

**Human required**

Roadmap: 'Check the SELinux context of the rules file' happens on the host.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] `ls -Z` shows the expected context.
- [x] As `polaris`, starting a job unit works and starting another unit is refused.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Check the SELinux context of the rules file.
- 2026-12-24: the owner reported that the step's Verify output matched its Expected output on the host. Claude Code did not see the host.
