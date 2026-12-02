---
id: T-009
title: "Confirm the host runs cgroup v2"
status: not_started
priority: P0
produces: []
blocked_by: [T-008]
updated: 2026-12-02
roadmap: "Stage P — Prepare (no code)"
---

# T-009 — Confirm the host runs cgroup v2

## Goal

`MemoryMax` and the other job-unit limits will actually be enforced.

## Who does it

**Human required**

Running a command on the real host is the owner's (roadmap Stage P).

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `stat -fc %T /sys/fs/cgroup` printed `cgroup2fs` on the host; result noted here.
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Confirm the host runs cgroup v2 (`stat -fc %T /sys/fs/cgroup` prints `cgroup2fs`).
