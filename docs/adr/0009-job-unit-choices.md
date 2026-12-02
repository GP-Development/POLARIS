# 0009 — Job unit: paths, placeholder, capability set and what is left out

- Status: proposed
- Date: 2026-12-02
- Roadmap step: M0, "Egress proxy and job unit", third item (`polaris-job@.service`); build step `m0/05-job-unit`; TODOs T-051, T-052, T-053

## Context

The roadmap lists the settings of the job unit but leaves several details open: how a
template unit names "that job's folder", how it names the agent's `~/.claude`, how to write
an "empty capability set", what the unit runs before the job runner exists (M1 step 5), and
whether to add hardening the roadmap does not list. The unit is the third layer of the
sandbox. Squid and the nftables rule (ADR 0003) are the first two. The owner chose each
item below with the most restrictive option that works as the recommendation.

## Decision

| Choice the roadmap did not make | Decision |
| --- | --- |
| Job folder | `ReadWritePaths=/srv/polaris/jobs/%i`. `%i` is the instance name, which is the job ID. No `-` prefix, so a missing folder stops the unit from starting: no folder, no job. |
| `~/.claude` | The fixed path `/var/lib/claude-svc/.claude` (the home that runbook step 5 gives `claude-svc`). `%h` is not used: in a system unit it is the manager's home, `/root`, not the home of `User=`. No `-` prefix. Runbook step 13 creates the folder (owner `claude-svc`, mode 0700). |
| Empty capability set | Two lines, both empty: `CapabilityBoundingSet=` and `AmbientCapabilities=`. In systemd an empty assignment means "the empty set". A test checks that each line exists once and is empty, because a later `CapabilityBoundingSet=CAP_X` would add power back. |
| `HTTPS_PROXY` | Written as `Environment=HTTPS_PROXY=http://127.0.0.1:3128`. It is an address, not a secret. |
| `ExecStart` | The placeholder `/usr/bin/true`, which does nothing. The header comment and a test mark it as a placeholder. M1 step 5 replaces that one line in a `[privileged]` PR. |
| `IPAddressAllow` | `localhost`, as the roadmap says. See the first consequence below. |
| Extra hardening | **None added.** No `ProtectHome`, `PrivateDevices`, `RestrictAddressFamilies` or `SystemCallFilter`. `JobUnitTest` fails if any setting appears that is not in its table, so adding one is always a deliberate change with the owner's approval. |
| Other lines | No `[Install]` section (polaris starts the unit by name, it is never enabled). No `Type=`, `Restart=` or ordering lines: the roadmap names none. |

## Alternatives considered

| Option | Why not |
| --- | --- |
| `ReadWritePaths=-/srv/polaris/jobs/%i` (ignore a missing folder) | The job would start with nothing writable and hide a failed prepare step. A stop is the safer failure. |
| `%h/.claude` | Resolves to `/root/.claude`: it would open the wrong folder to a job running as `claude-svc`. |
| `~/.claude` with a `-` prefix | Hides a missing login. The unit would start without the folder it needs. |
| Only `CapabilityBoundingSet=` | Same effect, but less plain to a reader and to the test. |
| `IPAddressAllow=127.0.0.1` | Closes the DNS-stub address in the unit too. It differs from the roadmap's wording, and the owner chose to keep the roadmap's. nftables already closes it. |
| A real runner path in `ExecStart` | The path is a guess about M1's design, and `systemd-analyze verify` fails on a file that is missing. Filtering that failure would weaken a check. |
| Add `ProtectHome`, `PrivateDevices`, socket and syscall filters now | Not in the roadmap. The owner decided to add none unasked. The syscall and socket filters can break Node-based tools in ways only a real run shows, and there is no job runner to test against yet. |
| `Requires=polaris-egress.service` | Not in the roadmap. A job still has `IPAddressDeny=any` if the nftables unit fails. |

## Security impact

S1 and S2. The unit makes the file system read-only except two folders, hides `/etc/polaris`,
drops every capability for good, forbids new privileges, limits memory to 1.5 GB and run
time to 3600 seconds, and limits the network to this machine with the proxy as the way out.

What the unit does **not** do, said plainly:

- **`localhost` is wider than the nftables rule.** `IPAddressAllow=localhost` means all of
  `127.0.0.0/8` and `::1`, on any port. That includes the DNS stub (`127.0.0.53`) that ADR 0003
  closes. The unit alone does not close a DNS channel; the nftables rule (only
  `127.0.0.1:3128`) does. The unit is the coarse layer and nftables is the narrow one.
- **A `%i` of `.` may widen the writable folder.** Checked with `systemd-analyze verify` on
  systemd 255: an instance name of `..` is refused ("path is not normalized, ignoring"), so
  that fails closed. An instance name of `.` raised no warning, and it probably makes the writable
  path the whole `/srv/polaris/jobs` folder instead of one job's folder. The resolved path could not
  be seen without a running manager, so this is observed behaviour, not proof. Two things bound it:
  the agent cannot start units (only `polaris` can, through the polkit rule of a later M0 item),
  and `/srv/polaris/jobs` is `polaris:polaris-job 0750`, so `claude-svc` still cannot write there
  by Unix permission (ADR 0002). **Follow-ups, not done here:** the executor (M1 step 5) must
  generate job IDs from a strict pattern and never take one from the agent; the polkit rule should
  match that pattern, not `polaris-job@*`.
- **Mount rights are not file rights.** `ReadWritePaths` only unlocks the mount. Writing still needs
  Unix permission on the folder, which is M1's executor's job (ADR 0002).
- **`~/.claude.json`.** Claude Code may keep some configuration in a file called `~/.claude.json`,
  beside the folder, not inside it. With only `~/.claude` writable, that write could fail. It cannot
  be tested here and needs a real run at M1 step 5. One possible fix then is to move the
  configuration directory inside `~/.claude`.
- **Exposure score.** `systemd-analyze security --offline=yes` on systemd 255 gives
  `5.9 MEDIUM` for this unit. That is the expected result of adding no hardening beyond the
  roadmap. It is informational, not a pass mark, and it differs by systemd version.

The tests prove the file's shape and that systemd accepts it. They do not prove that a job
cannot read `/etc/polaris/secrets` or cannot reach a blocked host. Only the M0 exit test on the real
host (SELinux, real users, real network) proves that.

## Consequences

Easier: one small file the owner can read in a minute, every value asserted by a test, and a
test that fails when anything is added unasked. Harder: the exposure score stays medium until
extra hardening is chosen; the placeholder must be replaced in M1; and the `%i` and
`~/.claude.json` points above need work in M1. Revisit when the job runner exists (M1 step 5),
when the polkit rule is written, if a real run shows `~/.claude.json` is needed, or if the
owner wants the extra hardening.
