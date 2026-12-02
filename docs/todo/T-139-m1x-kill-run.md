---
id: T-139
title: "Kill polaris during a real RUNNING job and check recovery"
status: not_started
priority: P0
produces: []
blocked_by: [T-138, T-132]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Exit test"
---

# T-139 — Kill polaris during a real RUNNING job and check recovery

## Goal

Recovery works on the host with real systemd and GitHub.

## Who does it

**Human required**

Running an exit test on the real host is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] No duplicate push or PR; trace shows the recovery path.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Killing `polaris` during RUNNING recovers cleanly (run)
