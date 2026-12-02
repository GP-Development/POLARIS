---
id: T-084
title: "Run the M0 exit test on the real host"
status: not_started
priority: P0
produces: []
blocked_by: [T-078, T-079, T-083, T-080, T-081, T-082, T-031, T-033, T-034, T-036, T-040, T-042, T-044, T-046, T-048, T-050, T-054, T-057, T-059, T-067, T-070, T-075, T-076]
updated: 2026-12-02
roadmap: "M0 — Hardening / Exit test"
---

# T-084 — Run the M0 exit test on the real host

## Goal

S1, S2, S7, S9 and S11 are proven on the host, not just in CI.

## Who does it

**Human required**

Running an exit test on the real host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] All five rows print the expected result.
- [ ] The output (no host names or IPs) is summarised here.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: M0 Exit test (run)
