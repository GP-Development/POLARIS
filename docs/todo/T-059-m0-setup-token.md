---
id: T-059
title: "Log in once as claude-svc with claude setup-token"
status: not_started
priority: P0
produces: []
blocked_by: [T-058, T-048, T-050]
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-059 — Log in once as claude-svc with claude setup-token

## Goal

Jobs can call the model API with the subscription login.

## Who does it

**Human required**

Creating and holding a credential is human-only.

Claude Code must not do this step. It may only explain it or update docs afterwards.

## Definition of done

- [ ] `claude-svc` is logged in; the login went through the proxy (Squid log shows it).
- [ ] The owner has recorded the result in this TODO's Notes (no secrets, no identifying data) and set the status.

## Notes

- Roadmap line covered: Log in once as `claude-svc` with `claude setup-token`.
- 2026-12-24: run `claude auth login` as in runbook step 16, not `claude setup-token` (ADR 0022). The title and roadmap line keep the old wording.
