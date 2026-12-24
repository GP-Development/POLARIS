---
id: T-058
title: "Write the runbook step for the one-time claude-svc login"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-029]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-058 — Write the runbook step for the one-time claude-svc login

## Goal

The owner can log `claude-svc` in through the proxy without the token touching chat, history or env vars.

## Who does it

**Both**

The text is repo work; the login itself is a credential only the owner creates.

- Claude Code: writes the step.
- Owner: follows it.

## Definition of done

- [x] The runbook step uses the proxy and says where the token is stored and its mode.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Log in once as `claude-svc` with `claude setup-token`.
- 2026-12-24: runbook step 16 written. Owner ruling: `claude auth login`, not `claude setup-token` (ADR 0022). The owner has not yet reviewed or run it.
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
