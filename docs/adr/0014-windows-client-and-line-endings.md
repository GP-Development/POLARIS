# 0014 — LF line endings everywhere, and PowerShell forms of the client commands

- Status: accepted
- Date: 2026-12-23
- Roadmap step: none

## Context

The owner's computer may run Windows 11. Two problems showed up on a real first setup
(TODO T-385). Git for Windows converted files to CRLF on checkout, so
`setup-host.sh` did not start, and the other files to be installed as root were not the
reviewed bytes. The checksum check passed anyway, because the list is made from that same
local copy. Also, the runbook's commands for your own computer needed bash tools
(`find`, `xargs`, `sha256sum`, `grep`). Constraints: the runbook stays platform-agnostic
(amendment A1: generalize, do not fork); no control gets weaker.

## Decision

1. `.gitattributes` holds `* text=auto eol=lf`. Every checkout gets LF, whatever
   `core.autocrlf` says. Git still detects binary files and leaves them alone.
2. Every `bash` block in the runbook that runs on the owner's computer is followed by a
   `powershell` block that does the same, written for Windows PowerShell 5.1 or later.
3. The PowerShell copy block refuses to make a checksum list if any file holds a carriage
   return, and deletes an older list first.
4. `setup-host.sh` is started with `bash`, because Windows `scp` does not keep the
   executable bit. The script points Windows users to the runbook for client blocks.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Require Git Bash on Windows | A Windows owner has to know which shell a block is for, and the line-ending problem stays. |
| Replace bash with PowerShell | Breaks the runbook for Linux and macOS. |
| Convert with `dos2unix` or `sed` on the host | Changes files after review and defeats the checksum. |
| A separate Windows runbook | Two documents drift apart. |
| Mark only shell scripts `eol=lf` | SSH, nftables, polkit and systemd files matter too, and a new file type is easy to forget. |

## Security impact

Supports S1, S2, S9 and S11: those controls are files under `deploy/system/`, and this
keeps the installed bytes equal to the reviewed bytes. No new access, port, secret or
dependency. Limits: a clone made before this change is not rewritten; a ZIP or a copy
edited by hand on Windows is not covered by Git; the checksum still proves only that the
host matches your copy, not that your copy matches the reviewed commit. The PowerShell
blocks are tested with PowerShell 7 on Linux and fake `ssh` and `scp`, not with Windows
PowerShell 5.1 against a real host.

## Consequences

- Easier: a Windows owner can follow the runbook from a normal PowerShell window.
- Harder: every client command now exists twice. The tests check that each has a twin
  that opens the same connections, not that the two are equal in every option.
- Revisit if a file in the repo must have CRLF endings (add a narrower rule for it).
