---
id: T-039
title: "Build idle-gated security updates"
status: not_started
priority: P1
produces: [deploy/system/systemd/polaris-update.timer, deploy/system/systemd/polaris-update.service, docs/runbook.md, docs/adr/README.md]
blocked_by: [T-147, T-102]
updated: 2026-12-02
roadmap: "M2 — Reconciler and self-deploy"
---

# T-039 — Build idle-gated security updates

## Goal

Security updates install automatically, but only when no job is running and the reconciler reports idle.

## Who does it

**Both**

ADR 0004 'Required follow-up (must be built; not optional)'. It needs a timer unit in `deploy/system/` that the owner applies.

- Claude Code: writes the units, the idle check, the test and the runbook step.
- Owner: applies the units by hand and retires manual updates.

## Definition of done

- [ ] With a fake active `polaris-job@` unit the update refuses to run (test).
- [ ] It never reboots and logs to the journal.
- [ ] The masked dnf-automatic timer is replaced, in the runbook.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: ADR 0004 required follow-up (not a roadmap box)
- Owner decision 2026-12-02: add idle-gated security updates as its own TODO under M2 (Q1). Plan question Q9 (the `security-updates` ops verb) was closed as a duplicate of Q1.
