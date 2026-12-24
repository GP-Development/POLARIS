---
id: T-387
title: "Stop setup-host.sh Verify blocks ending at the first expected failure"
status: in_review
priority: P2
produces: [docs/adr/0017-setup-script-checks-run-to-end.md, docs/runbook.md, docs/security/controls.md]
blocked_by: []
updated: 2026-12-24
roadmap: none
---

# T-387 — Stop setup-host.sh Verify blocks ending at the first expected failure

## Goal

Every command in a Verify block runs under `setup-host.sh`, including those expected to exit non-zero.

## Who does it

**Both**

- Claude Code: changes the script or the Verify blocks, with tests.
- Owner: runs `--verify` on the host and compares with Expected output.

## Definition of done

- [x] A test shows that a Verify block continues past a command that is expected to fail.
- [x] Command blocks still stop at the first failure.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- `run_child` in `deploy/system/bootstrap/setup-host.sh` uses `bash -euo pipefail` for Verify blocks too, so the rest of a check is silently skipped.
- From reading the script, not from a run: steps 4, 7, 10, 11 and 14 (reported by the owner), and also step 1 (`getent` before `echo`). Step 8 ends with `ausearch`, which exits 1 when there is nothing to report.
- Related, seen during T-386: step 7 copies the PostgreSQL `.orig` backups with `cp -p`, so a rerun overwrites them with the POLARIS files.
- Confirmed 2026-12-24 by running each Verify block with faked host commands: steps 1 (clean host only), 4, 7, 10 and both blocks of 14 end early. Step 14 block 1 does so only if the polkit journal has no matching line; step 11 only if `grep -r` reports a read error. Steps 6 and 8 run to the end but report a non-zero status.
- Fixed 2026-12-24 (ADR 0017). Seen on the host at step 10. Still open: the owner runs `--verify` on the host.
