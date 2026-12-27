---
id: T-385
title: "Make the deployment commands work from Windows PowerShell and force LF line endings"
status: done
priority: P1
produces: [docs/adr/0014-windows-client-and-line-endings.md, docs/runbook.md, docs/security/controls.md]
blocked_by: []
updated: 2026-12-27
roadmap: none
---

# T-385 — Make the deployment commands work from Windows PowerShell and force LF line endings

## Goal

The owner can follow the runbook from Windows 11 PowerShell, and a Windows checkout can no longer change the files that get installed on the host.

## Who does it

**Both**

- Claude Code: writes the tests, `.gitattributes`, the PowerShell blocks, the ADR and the controls row.
- Owner: accepts or rejects the ADR, merges, clones again, and runs the commands on a real Windows computer.

## Definition of done

- [x] `.gitattributes` forces LF, and a test shows it beats `core.autocrlf=true`.
- [x] Every client-side block in the runbook has a PowerShell twin, and tests run the copy and login-check blocks.
- [x] The owner has run the PowerShell blocks on Windows 11 (Windows PowerShell 5.1 is not tested in CI).
- [x] The owner has accepted ADR 0014 (2026-12-23).
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes
- Asked for by the owner 2026-12-23, after a real setup failed with `bash\r`.
- 2026-12-27: Checked and kept `in_review`. PR #16 is merged. Owner to confirm: the PowerShell blocks on Windows 11.
- 2026-12-27: the owner confirmed the PowerShell blocks now work on Windows 11; earlier failures were reported and fixed. The owner did not state the PowerShell version.
