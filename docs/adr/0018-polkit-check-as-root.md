# 0018 — Runbook Check A asks polkit as root about a polaris process

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Egress proxy and job unit"; TODO T-389

## Context

Runbook step 14, Check A, asked polkit about eight requests by running `pkcheck` as
`polaris` with `--detail unit ... --detail verb ...`. polkit lets only root, or the owner
of an action, pass details. So polkit refused the call itself, before it read any rule.
All eight lines were non-zero, the two that should be `0` could never appear, and
`>/dev/null 2>&1` hid the reason. Reproduced with polkit 124 on a private bus. The RHEL 9
version has not been tried.

## Decision

Root runs `pkcheck` and asks about a short-lived `sleep` process that runs as `polaris`
(started with `setpriv`). The check prints the process's user, and the owner must see
`polaris`. The polkit rule does not change.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Add an action-owner annotation so `polaris` may pass details | Changes the system's policy and gives `polaris` a new right, only to make a check work. |
| Drop Check A and rely on Check B | Check B tries three requests. Check A also tries bad unit names. |
| Trust the fake-request tests | They run the rule in Node. They cannot show that polkitd on the host loads it. |

## Security impact

Touches S1 and S11. `polaris` gets no new right. Root asks a question and changes nothing
beyond starting and killing one `sleep`. If `setpriv` failed to drop to `polaris`, polkit
would be asked about root, every line would show `0`, and the owner would see the mismatch
and the wrong `subject:` line.

## Consequences

- Easier: Check A can now match its Expected output.
- Harder: the check needs `sudo` and `setpriv` (part of the base system).
- Revisit when the orchestrator service exists and can be the subject itself.
