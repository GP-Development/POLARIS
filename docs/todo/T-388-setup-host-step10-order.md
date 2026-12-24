---
id: T-388
title: "Make setup-host.sh run step 10's Verify before loading the rule at boot"
status: not_started
priority: P2
produces: []
blocked_by: []
updated: 2026-12-24
roadmap: none
---

# T-388 — Make setup-host.sh run step 10's Verify before loading the rule at boot

## Goal

The script offers step 10's Verify after the runtime load and before the boot unit is installed, as the runbook says.

## Who does it

**Both**

- Claude Code: changes the script, with tests.
- Owner: runs step 10 on a host and compares with Expected output.

## Definition of done

- [ ] A test shows the script cannot install the boot unit before the runtime check of step 10.
- [ ] The runbook and the script stay identical (the sync tests pass).
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Found 2026-12-24 while planning T-387. The runbook says "After Verify passes, run the second block". The script runs both command blocks, then Verify. A typed `second-session-ok` comes before the second block, but no check does.
- The same Verify expects `enabled` on its last line, which is only true after the second block. The fix must cover both runs.
- Security invariant(s): S2.
