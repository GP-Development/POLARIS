# 0020 — Install Claude Code from the signed package repo, disabled by default

- Status: proposed
- Date: 2026-12-24
- Roadmap step: M0, "Host and users", second item ("Claude Code pinned and updated by the owner"); T-040

## Context

The host needs Claude Code before any job can run. The roadmap says it is pinned and
updated by the owner, but not how to install it. Step 4 runs `dnf upgrade` with all
updates (ADR 0004), so a package from an enabled repository would change without a
separate decision.

The roadmap also says Stage P is signed off before M0 starts. It is not (T-029). M0 host
work is already applied, and this task needs none of the missing Stage P credentials.

## Decision

- Install the `claude-code` package from Anthropic's dnf repository, `stable` channel.
- The repository is shipped as `deploy/system/claude-code/claude-code.repo` with
  `enabled=0`. That is the pin. Updates name it with `--enablerepo=claude-code`.
- `gpgcheck=1`. The signing key is stored locally, and only after the downloaded file is
  shown to hold one key with the documented fingerprint.
- Owner ruling, 2026-12-24: T-040 starts before the Stage P sign-off. T-029 stays open and
  other tasks stay blocked by it.

## Alternatives considered

| Option | Why not |
| --- | --- |
| The `curl \| bash` installer | Runs a script nobody reviewed, installs per user and updates itself. |
| npm | Adds Node.js and its package tree to the host. |
| Enabled repository plus `versionlock` or `exclude=` | More parts (a plugin or an override flag) for the same result. |
| Verify one release manifest and copy the binary by hand | Strong, but many manual steps each update, with no package record. |

## Security impact

Supports S2: the agent binary is root-owned, so `claude-svc` cannot change it, and the
egress allowlist is unchanged because the admin does the download. New supply-chain
trust: Anthropic's signing key and each release the owner accepts. A release signed with
that key is not inspected.

## Consequences

The agent changes only on purpose, and the owner must remember to update it, including for
security fixes. Unverified until run on a host: that the repository serves this host's
version and architecture, that it keeps old versions for a downgrade, and the installed
path and mode. The setup documentation asks for 4 GB of memory, while a job is capped at
1.5 GB (ADR 0009); check this on the first real job. Revisit if the repository or key
changes.
