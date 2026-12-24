---
id: T-047
title: "Review the Squid egress proxy files and runbook step"
status: done
priority: P0
produces: [deploy/system/squid/squid.conf, deploy/system/squid/squid.service.d/10-polaris-proxy.conf, docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-047 — Review the Squid egress proxy files and runbook step

## Goal

The agent's only way out is a proxy that allows three model-API domains on 443.

## Who does it

**Both**

The files and runbook text are in the repo; only the owner can check them against the real host.

- Claude Code: wrote the files, the runbook step and the tests (merged in PR 2).
- Owner: reviews them before applying.

## Definition of done

- [x] The files and runbook step exist and their static and parser tests pass in CI.
- [x] The owner has read them and agrees they match the decision ADRs.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Squid as `polaris-proxy` on 127.0.0.1:3128: CONNECT to port 443 only; `dstdomain` allowlist = ...
- Security invariant(s): S2.
- Exists in the repo (merged in PR 2, M0 step 1): `deploy/system/squid/squid.conf`, `squid.service.d/10-polaris-proxy.conf`, runbook Step 8, `SquidTest` and `SquidParserTest`. The owner still has to verify: that Squid runs as `polaris-proxy` on 127.0.0.1:3128 and a non-allowlisted host gets 403 and is logged. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-048 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
