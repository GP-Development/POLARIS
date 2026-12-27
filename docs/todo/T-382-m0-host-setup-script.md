---
id: T-382
title: "Host setup script synced with runbook"
status: done
priority: P2
produces: [docs/runbook.md, docs/adr/0011-host-setup-script.md]
blocked_by: []
updated: 2026-12-27
roadmap: "M0 — Hardening"
---

# T-382 — Host setup script synced with runbook

## Goal

The owner can run the runbook's host-hardening steps from one script, one block at a time,
and the script can never drift from the runbook: a test fails if any command or Verify
block differs.

## Who does it

**Both**

The script and its tests are repo-only work. Running it on a host, and judging whether it is
a good idea at all, are the owner's (CLAUDE.md section 2: the owner applies `deploy/system/` by hand).

- Claude Code: writes the sync tests first, the script, the runbook section, ADR 0011 and the controls rows, and opens the PR.
- Owner: updates the private plan first (`docs/process/session-loop.md`), reviews the script and ADR 0011 and accepts or rejects the ADR, runs `--dry-run` and then a real run on a snapshot host, and merges.

## Definition of done

- [x] `tests/unit/test_setup_script_sync.py` written before the script, and it passes.
- [x] Mutation check: changing one command in the script, the same command in the runbook, or removing a lockout confirmation each fails a test.
- [x] A controls row for the script and for the sync test is in `docs/security/controls.md`.
- [x] The owner has accepted or rejected ADR 0011.
- [x] The owner has run `--dry-run`, then a real run on a snapshot host, and compared each step's Verify output with the runbook. **Not done by Claude Code: CI cannot run privileged steps.**
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: M0, "Host and users" (the runbook steps); the roadmap does not mention a script, so the owner updates the private plan first.
- Security invariant(s): supports S1, S2, S9, S11 (it runs the runbook's own commands unchanged and must not weaken them).
- Design choices: ADR 0011 (location, owner-run, exact-text test, refusals, print-only blocks).
- Not built, by decision: a fully automatic mode, `shellcheck` in CI (a new dependency, the owner's call).
- The script's interactive path (prompts, typed confirmations, running blocks) is **not exercised by any test**: it refuses to run anywhere but a RHEL-compatible 9 host. Tests cover the refusals, `--dry-run`, argument handling and the exact-text match.
- 2026-12-27: Checked and kept `in_review`. PR #9 is merged; ADR 0011 is accepted (commit 923cf9e). Owner to confirm: a `--dry-run` and a real run on a snapshot host.
- 2026-12-27: the owner confirmed a dry run and a real run on a snapshot host, with each Verify output compared. Claude Code did not see that run.
