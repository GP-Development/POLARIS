# 0005 — SSH hardening values and key handling

- Status: proposed
- Date: 2026-12-02
- Roadmap step: M0, "Host and users", first line; build step `m0/01-host-runbook`

## Context

The roadmap asks for "SSH key-only for admin; `PasswordAuthentication no`,
`PermitRootLogin no`". It does not choose the other sshd options, how the admin name stays
out of the repository (S12), how sshd reads the drop-in, or where the ops-agent key lives.
SSH is also the step most likely to lock the owner out of the host.

## Decision

- **Strict option set**, in `deploy/system/ssh/00-polaris-hardening.conf`:
  `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `PermitRootLogin no`,
  `PubkeyAuthentication yes`, `AuthenticationMethods publickey`,
  `PermitEmptyPasswords no`, `X11Forwarding no`, `AllowAgentForwarding no`,
  `AllowTcpForwarding no`, `PermitTunnel no`, `MaxAuthTries 3`, `LoginGraceTime 30`,
  `ClientAliveInterval 300`, `ClientAliveCountMax 2`.
- **File name `00-`.** sshd keeps the first value it reads and includes the folder in
  alphabetical order. Cloud images can ship a later file that turns passwords back on. The
  result is checked with `sshd -T`, not by reading files.
- **`AllowUsers` comes from a template.** It must name the admin account, which must not
  be in this repo. The runbook builds `10-polaris-allowusers.conf` from `id -un`, and the
  list is `<admin> ops-agent`. `AllowUsers` lines add up across files, so no clash.
- **Two key pairs.** The admin key and the ops-agent key are different. The ops-agent key
  line starts with `restrict,pty`. It is present in no other `authorized_keys`, and the
  runbook searches for it. The ops-agent home, `.ssh` and `authorized_keys` are root-owned.
- **Order and method.** Admin path proven first (step 3), ops-agent login proven (step 11),
  sshd last (step 12). `sshd -t` before applying. `reload`, never `restart`. A second
  session is opened and tested before the first is closed.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Only the roadmap's two options plus `AllowUsers` | Leaves forwarding and agent forwarding on, so a stolen key becomes a tunnel. |
| Add `from=` source-address limits | Needs the owner's address, which is identifying data (S12), and risks a lockout if it changes. |
| Put `AllowUsers admin ...` in the repo file | The word `admin` would stand for a real account name on a real host, or the file would be edited by hand. |
| Move all `authorized_keys` to `/etc/ssh/authorized_keys/%u` | Changes the admin's lookup path (lockout risk) and raises an SELinux labelling question. |
| One key pair for both accounts | One stolen key opens both. |
| `systemctl restart sshd` | Can drop the working session. `reload` keeps it. |

## Security impact

S9 (supporting; not a numbered invariant): only key authentication, only two accounts,
no tunnels, so a scan or a leaked password gets nothing. S11 (login half): the ops-agent
key cannot forward or start scripts, and the account cannot add keys to itself. The
sudoers lines and the `agent-ops` verbs that complete S11 are a later M0 step.

## Consequences

Reviewable in a PR; verified on the host with `sshd -T`; CI parses the file with a real
`sshd` and checks that a cloud-image style later file loses
(`tests/unit/test_host_config_parsers.py`). Harder: a typo in `AllowUsers` can lock the
owner out, which is why the runbook puts STOP AND CHECK first and keeps the first session
open. Revisit when OpenSSH changes an option name, if more accounts need SSH, or if a bastion
host is added.
