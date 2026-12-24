---
id: T-071
title: "Decide and record the nine agent-ops verbs"
status: in_review
priority: P0
produces: [docs/adr/README.md]
blocked_by: [T-029]
updated: 2026-12-24
roadmap: "M0 — Hardening / Ops agent"
---

# T-071 — Decide and record the nine agent-ops verbs

## Goal

The exact verbs and arguments the ops agent may run are written down before any code.

## Who does it

**Both**

The roadmap says 'nine verbs' but does not name them; the choice is the owner's (CLAUDE.md section 1).

- Claude Code: drafts the ADR from the owner's list.
- Owner: supplies the verbs from the private plan and accepts the ADR.

## Definition of done

- [ ] An accepted ADR lists the nine verbs, each with its exact argument and why it is needed.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: a `case` over the nine verbs
- Security invariant(s): S11.
- The owner supplied the nine verbs on 2026-12-02 (from the private plan): `status` (service status for polaris, polaris-proxy and postgresql, plus disk and memory); `restart-polaris` (`systemctl restart polaris.service`); `restart-proxy` (restarts `polaris-proxy.service`); `restart-postgres` (restarts `postgresql.service`); `rotate-logs` (vacuums journald to its 500 MB cap and rotates `/var/log/polaris/`); `clean-jobs` (deletes job folders past the retention set in the private plan); `security-updates` (`dnf upgrade --security -y`); `disk-report` (the largest folders under `/srv`, `/var` and `/home`); `deploy-status` (deployed commit, last deploy result, whether `deploy.hold` is set; read-only). Plan question Q9 (`security-updates` vs ADR 0004) was closed by the owner as a duplicate of Q1: updates stay by hand per ADR 0004, so the ADR must say how this verb fits that (owner-triggered, never while a job runs). Open (Q6): where the `clean-jobs` retention value lives (a config key?).
- 2026-12-24: the owner accepted ADR 0023. It records each verb and settles Q6 (a
  root-owned file on the host).
