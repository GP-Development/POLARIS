---
id: T-389
title: "Audit the host setup code for first-run failures on a real RHEL-compatible 9 host"
status: done
priority: P0
produces: [docs/adr/0018-polkit-check-as-root.md, docs/runbook.md, docs/security/controls.md]
blocked_by: []
updated: 2026-12-27
roadmap: "M0 — Hardening"
---

# T-389 — Audit the host setup code for first-run failures on a real RHEL-compatible 9 host

## Goal

The owner can run the M0 host setup on a real RHEL-compatible 9 host without a step failing for a reason the repository could have caught, and each kind of failure found has a test where one is possible.

## Who does it

**Both**

- Claude Code: audits every command, Verify block and installed file, writes the tests first, then the fixes and docs.
- Owner: approves the plan, copies the files to the host, runs the checks by hand and merges.

## Definition of done

- [x] The owner has a table of findings, each marked reproduced or read only.
- [x] The owner has approved the plan.
- [x] Each approved fix has a test that fails without it, or a stated reason why no test can.
- [x] The checksum list and the re-copy steps work on a host that has run some steps already.
- [x] The owner has run the changed checks on a real host.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Audit only until the owner approves the plan. T-388 (step 10 order) is not fixed here unless the owner says so.
- Security invariant(s): S1, S2, S9, S11.
- Plan approved 2026-12-24. Not done on purpose: F10 (a squid update may reset the owner of
  `squid.conf`; not confirmed on a host) and T-388.
- 2026-12-27: Checked and kept `in_review`. PR #19 is merged. Owner to confirm: the checksum and re-copy steps on a partly set up host, and the changed checks on a real host.
- 2026-12-27: the owner confirmed the re-copy and checksum on a partly set up host (all `OK`).
- 2026-12-27: the owner ran `setup-host.sh --verify` for steps 2 to 12 and 14 and pasted the output
  into the session; it matched Expected output. Step 3 and the client checks of steps 11 and
  12 were run by the owner and reported as matching. Step 11 first also found the public key
  in the admin's shell history; the owner cleared it and reran the check, which then matched.
  Step 14 Check B was not rerun (`--verify` leaves it out).
