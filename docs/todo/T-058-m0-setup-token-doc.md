---
id: T-058
title: "Write the runbook step for the one-time claude-svc login"
status: not_started
priority: P0
produces: [docs/runbook.md]
blocked_by: [T-029]
updated: 2026-12-02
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

- [ ] The runbook step uses the proxy and says where the token is stored and its mode.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Log in once as `claude-svc` with `claude setup-token`.
