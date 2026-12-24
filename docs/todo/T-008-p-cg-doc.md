---
id: T-008
title: "Write the runbook step that checks cgroup v2"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-008 — Write the runbook step that checks cgroup v2

## Goal

The owner can confirm the host supports the systemd limits the job unit relies on.

## Who does it

**Both**

The text is repo work; running it is the owner's on the host.

- Claude Code: wrote runbook Step 2.
- Owner: runs it on the host.

## Definition of done

- [x] Runbook Step 2 gives the command and the expected `cgroup2fs` output.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Confirm the host runs cgroup v2 (`stat -fc %T /sys/fs/cgroup` prints `cgroup2fs`).
- Exists in the repo (merged in PR 2, M0 step 1): `docs/runbook.md` Step 2 (check cgroup v2). The owner still has to verify: the command and expected output on the real host. Do not mark done until the owner has applied it on the host (see the TODO for confirming cgroup v2).
- The host action is tracked in T-009 (Human required).
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
