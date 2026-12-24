---
id: T-075
title: "Install the ops-agent sudoers file on the host"
status: done
priority: P0
produces: []
blocked_by: [T-074, T-073]
updated: 2026-12-24
roadmap: "M0 — Hardening / Ops agent"
---

# T-075 — Install the ops-agent sudoers file on the host

## Goal

S11 holds on the host.

## Who does it

**Human required**

Applying `deploy/system/` is the owner's.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [x] `sudo -l` as `ops-agent` lists only the nine verbs.
- [x] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Sudoers (install)
- Security invariant(s): S11.
- 2026-12-24 (owner's report, recorded by Claude Code at the owner's request): runbook step 18 run.
  `sudo -l -U ops-agent`, run by the admin, listed exactly the nine lines. `visudo -c` passed, the
  file is `440 root:root`, and `ops-agent` is in no other group. Logged in as `ops-agent`, an extra
  argument and another command were refused. The owner then reported the step done.
