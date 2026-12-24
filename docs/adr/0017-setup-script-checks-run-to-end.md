# 0017 — Run Verify blocks to their end in the host setup script

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Host and users" and the runbook "Host hardening (M0)"; TODO T-387

## Context

ADR 0011 says the host setup script stops at the first failing command in a block. The
script used `bash -euo pipefail` for Verify blocks too. Several checks hold commands that
must fail: in step 10, a direct connection from `claude-svc` has to be refused. The script
stopped there, so the commands after it never ran. The owner could answer "yes, it
matches" after seeing only part of a check.

## Decision

Command blocks keep `bash -euo pipefail`. Verify blocks run with plain `bash -c`, so they
behave as they do when typed. Their exit status is ignored: the owner compares the output
with Expected output. This narrows the "stops at the first failing command" text of ADR
0011 to command blocks. The rest of ADR 0011 stands.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Add `|| true` to each command that must fail | Changes the text the owner reads and types, and a new check could forget it. |
| Keep the exit status of the last command as a warning | Several checks end on a command that exits non-zero when all is well, so the warning is mostly false. |
| Have the script compare output with Expected output | Outputs vary by host (user numbers, versions, error wording). A wrong matcher could pass a broken control. |

## Security impact

Supports S1, S2, S9 and S11: a check that stops half way can hide a control that does not
work. No new command, privilege, network access or dependency. Command blocks, the ones
that change the host, fail closed as before, and a test proves it. In a check, a later
command now runs after an earlier one failed. The checks only read, or probe in ways chosen
to be harmless (step 14).

## Consequences

- Easier: every line of a check is printed.
- Harder: `--verify` no longer exits 1 when a command in a check fails. It never compared
  output, so read all of it.
- Revisit if the script should ever judge a check itself.
