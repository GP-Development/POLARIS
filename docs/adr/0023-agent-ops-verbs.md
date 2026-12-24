# 0023 — Agent-ops verbs

- Status: accepted
- Date: 2026-12-24
- Roadmap step: M0, "Ops agent" (T-071)

## Context

`ops-agent` is an AI agent that logs in over SSH (runbook step 11). It reads logs and error
messages, and text in those can try to steer it. Some upkeep needs root. The roadmap gives
it a root-owned script with "a `case` over the nine verbs" and one `sudoers` line per verb,
so that no argument reaches a shell (invariant S11). It does not name the verbs.

The owner supplied the nine verbs on 2026-12-02. Reading them against the host as built
showed problems, which the owner ruled on (2026-12-24):

- Two verbs name `polaris-proxy.service`. The proxy runs as `squid.service`;
  `polaris-proxy` is only its user (ADR 0016).
- `security-updates` was `dnf upgrade --security -y`. `sudo` cannot tell whether the owner
  asked for a run, and ADR 0004 says updates happen by hand, never while a job runs.
- `polaris.service`, `deploy.hold` and the deploy record do not exist before M2.
- No journald cap and no rotation for `/var/log/polaris/` exist.
- `disk-report` over `/home` and `/srv` would show names (accounts, projects, job ids).
- `clean-jobs` deletes folders, partly written by the coding agent, and its retention
  value had no home.

## Decision

`/usr/local/lib/agent-ops/agent-ops` accepts exactly one argument, one of the nine words
below, matched literally. Anything else (no argument, two arguments, another word) exits
non-zero and does nothing. The argument is never placed into a command, expanded or printed.
No verb starts a shell, an editor or a pager. `sudoers` holds one line per word, with no
wildcard.

**A job is active** when any `polaris-job@*` unit is `active`, `activating`, `deactivating`
or `reloading`. If that check fails, the answer is "active". Verbs that say "refuses while a
job is active" change nothing and exit non-zero.

| Verb | What it does | Why it is needed |
| --- | --- | --- |
| `status` | Prints the state of `polaris.service`, `squid.service` and `postgresql.service`, then disk and memory use. No log lines. | First look at a problem. |
| `restart-polaris` | Restarts `polaris.service`. Says "not installed" and exits non-zero until M2. Refuses while a job is active. | Recover a stuck orchestrator. |
| `restart-proxy` | Restarts `squid.service`. Refuses while a job is active. | Recover the proxy. |
| `restart-postgres` | Restarts `postgresql.service`. Refuses while a job is active. | Recover the database. |
| `rotate-logs` | Rotates the journal and trims it to 500 MB. Runs `logrotate` on the POLARIS log file rules, without forcing. | Free disk used by logs. |
| `clean-jobs` | Deletes old job folders (rules below). | Free disk used by finished jobs. |
| `security-updates` | Installs security updates, only with the owner's permit (rules below). | Apply an urgent fix. |
| `disk-report` | Prints the size of each path in a fixed list: `/home`, `/srv/polaris/mirrors`, `/srv/polaris/jobs`, `/var/log`, `/var/log/journal`, `/var/lib/pgsql`, `/var/lib/claude-svc`, `/var/spool/squid`, `/var/cache/dnf`. No name read from disk is printed. | Find what is filling the disk. |
| `deploy-status` | Read-only. Until M2, prints "not built yet" for the deployed commit, the last deploy result and `deploy.hold`. | Answer "what is running?". |

### `clean-jobs`

- The number of days is one line in `/etc/polaris/agent-ops.clean-jobs-days`, a root-owned
  file that the owner writes. It is a whole number from 1 to 3650. A missing, linked,
  wrongly owned or invalid file means nothing is deleted.
- Only real directories directly under `/srv/polaris/jobs` whose names are job ids
  (the pattern of the polkit rule, ADR 0010) and that are older than that many days.
- Deletion runs as `polaris`, not root. `polaris` may write to `/srv/polaris`, so a swapped
  link must not give the deletion root's reach. It never follows a link or crosses into
  another file system.
- Refuses while a job is active. Prints counts, not names.

### `security-updates`

- The owner, as admin, first creates the permit
  `/etc/polaris/agent-ops.permit-security-updates`. `ops-agent` cannot create it.
- The permit must be a root-owned regular file, not a link, not writable by group or others,
  and younger than 60 minutes. It is checked after the job check and removed before `dnf`
  starts, so one permit gives at most one run.
- `dnf upgrade --security` runs as its own systemd unit, so a dropped SSH session does not
  cut it off, and two cannot run at once.
- It must not trust a new package signing key by itself.
- Afterwards the owner runs the Verify commands of runbook steps 7 to 14, as ADR 0004 says.

### Logs

journald gets `Storage=persistent` and `SystemMaxUse=500M`. Without a persistent journal the
cap would apply to nothing that survives a restart.

## Alternatives considered

| Option | Why not |
| --- | --- |
| `security-updates` only lists pending fixes | Safest, and it was recommended. The owner wants the agent able to install, with a permit. |
| `security-updates` installs without a permit | A steered agent could change SSH, `sudo` or the proxy with nobody watching. |
| A unit alias `polaris-proxy.service` | One more privileged file for a name only. |
| `disk-report` lists the largest folders it finds | Folder names would reach an AI agent. |
| Retention number written in the script | The number is instance data, and a change would need a new install. |
| `clean-jobs` deletes as root | A link planted in a folder `polaris` owns could point it anywhere. |
| Restart verbs ignore running jobs | A restart can break a job; the admin can still restart by hand. |

## Security impact

S11. `ops-agent` gains these nine root actions and no others. It cannot edit the script, the
`sudoers` file or the folders above them: all are root-owned. It cannot create the permit or
change the retention number.

What it can still do, and could before this decision:

- It has an ordinary shell (ADR 0002). S11 limits what runs as root, nothing else.
- Its outbound network is open. The nftables rule covers only `claude-svc` (ADR 0003). A
  TODO tracks restricting it.

Risks accepted: an allowed verb can be run at a bad moment (restarts between jobs, again and
again); a job can start just after the job check, once jobs exist; trimming the journal
removes old records, including old `sudo` records; a permitted update can change a control.

Not proven until tried on the host: that key trust is really blocked (the planned
`--setopt=*.gpgkey=` comes from memory), and that the distro publishes the advisory data
that `--security` needs.

## Consequences

Routine recovery no longer needs an admin session, and every root action is a line in the
`sudo` log. A permitted update still needs the owner twice (permit, then Verify), so it
saves little over running `dnf` by hand. New privileged files: the script, the `sudoers`
file, a journald drop-in and a logrotate file.

Revisit when: M1 defines who owns files inside job folders (`clean-jobs` may fail to delete
them as `polaris`); M2 adds `polaris.service`, deploys and `deploy.hold` (`restart-polaris`,
`deploy-status`); or idle-gated automatic updates replace `security-updates` (ADR 0004).
