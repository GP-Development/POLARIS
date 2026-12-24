---
id: T-049
title: "Review the nftables egress rule and runbook step"
status: done
priority: P0
produces: [deploy/system/nftables/polaris-egress.nft, deploy/system/nftables/polaris-egress.service, docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "M0 — Hardening / Egress proxy and job unit"
---

# T-049 — Review the nftables egress rule and runbook step

## Goal

Even if the agent ignores the proxy setting, the kernel drops its traffic.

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

- Roadmap line covered: nftables owner match drops every outbound packet from the `claude-svc` UID except to localhost
- Security invariant(s): S2.
- Exists in the repo (merged in PR 2, M0 step 1): `deploy/system/nftables/polaris-egress.nft`, `polaris-egress.service`, runbook Step 10, ADR 0003, `NftablesTest` and `NftablesParserTest`. The owner still has to verify: that the rule survives a reboot and a direct connection from `claude-svc` to a public IP is dropped. Do not mark done until the owner has applied it on the host (see the matching 'apply' TODO).
- The host action is tracked in T-050 (Human required).
- 2026-12-24: the owner reported that they reviewed the files and runbook text and accept them. CI passed on the merged commits.
