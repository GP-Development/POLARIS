# 0002 — Host target, accounts, folders and database access

- Status: accepted
- Date: 2026-12-02
- Roadmap step: M0, "Host and users" (all five lines) and the PostgreSQL line; build step `m0/01-host-runbook`

## Context

The roadmap says what the M0 host needs (users, groups, folders, PostgreSQL on a Unix
socket) but not which operating system, nor several values that decide how well the
accounts stay apart. The runbook (`docs/runbook.md`, "Host hardening (M0)") has to type
real commands, so each of these had to be chosen. The roadmap mentions SELinux, which
points to a RHEL-compatible system. Security comes first; the most restrictive option that
works was proposed for each item and the owner chose.

## Decision

| Choice the roadmap did not make | Decision |
| --- | --- |
| Operating system | RHEL-compatible 9 only (RHEL, Rocky Linux, AlmaLinux). SELinux stays `Enforcing`. Debian and Ubuntu are not covered. |
| `polaris` login | `nologin` shell, home `/var/lib/polaris`. Not in SSH `AllowUsers`. Entered for checks with `sudo -u polaris`. |
| `claude-svc` | `nologin`, home `/var/lib/claude-svc`, member of `polaris-job` only. Not in `polaris` or `polaris-read`. |
| `ops-agent` | Login shell `/bin/bash` (a terminal needs one), password locked, key-only. |
| `polaris-read` | Group exists, **no members** at M0. M1 adds a member only when something needs to read the mirrors. |
| `/srv/polaris` | `polaris:polaris 0711`: others can walk through, not list. |
| `/srv/polaris/mirrors` | `polaris:polaris-read 2750` (setgid so new files keep the group). |
| `/srv/polaris/jobs` | `polaris:polaris-job 0750`. Per-job write access is M1's executor's job. |
| `/etc/polaris` | `root:polaris 0750`. `claude-svc` cannot enter, so it cannot reach `secrets/`. |
| `/etc/polaris/secrets` | `polaris:polaris 0700`, no files created. |
| PostgreSQL socket | `/run/postgresql`, mode 0770, group `polaris`; `listen_addresses = ''`. The `postgres` OS user joins group `polaris` so the server may set that group on the socket. |
| Database access | Peer authentication. `pg_ident` maps exactly OS user `polaris` to role `polaris_rw`. `pg_hba` has only `local` lines and ends with `reject`. |
| Role created now | `polaris_rw` only: `LOGIN`, no superuser, no create-db, no create-role, no replication, no row-security bypass, no password. No database and no schema. |
| Admin `sudo` | Left as the image ships it. A separate admin key pair is added. Passworded `sudo` is a possible later hardening. |
| ops-agent key location | Default sshd path, but root-owned: home `root:ops-agent 0750`, `.ssh` and `authorized_keys` owned by root. The account cannot add keys to itself. |
| Inbound firewall | firewalld, `public` zone, SSH only, applied at runtime first and saved only after a second session works. |

**Cross-step note for M1.** `polaris_rw` exists after this step. M1's `0001_init.sql`
lists roles `polaris_rw`, `polaris_migrator` and `agent_ro`. It must not simply
`CREATE ROLE polaris_rw` again (that fails). It should create the role only if it is
missing, and it adds its own `pg_hba` and `pg_ident` lines for the other roles.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Debian or Ubuntu as well | Doubles the files and runbook branches (`apt`, AppArmor, another PostgreSQL source). Neither can be tested on a real host here. Roadmap already assumes SELinux. |
| `polaris` with a login shell | Gains nothing at runtime; widens what a stolen service account could do. |
| `claude-svc` in `polaris-read` | The agent would read every repo mirror. Access is added when M1 shows what is needed. |
| `/srv/polaris/jobs` as `0770` | Lets the agent create files beside other jobs. |
| Default PostgreSQL socket mode 0777 | Any local user could attempt a login. One layer (peer auth) instead of two. |
| A dedicated group for the database socket | A third custom group beyond the roadmap's two. Reusing `polaris` keeps the group list as the roadmap wrote it. |
| User-owned `authorized_keys` for ops-agent | The account could add keys and persist. |
| `AuthorizedKeysFile` under `/etc/ssh` for all users | Also changes the admin lookup path (lockout risk) and raises an SELinux labelling question. |
| Password for admin `sudo` now | Adds a secret and a lockout risk in the same step. Better as its own later change. |

## Security impact

S1: the agent account shares no group with the account that owns the secrets, and cannot
enter `/etc/polaris`. The database refuses it twice (socket permission, then `reject`).
S9 (support): SSH accepts only admin and ops-agent (see ADR 0005). S11 (the login half):
the ops-agent key is root-owned. None of this is proven on a real host until the M0 exit
test runs; the runbook's verify steps and static tests only check the shape.

Side effect to know: the `postgres` OS user gains membership of group `polaris`. Nothing is
group-readable by `polaris` that matters (secrets are 0600 owned by `polaris`, not shared).

## Consequences

One tested path, fewer files, and the owner can explain every account and folder. Harder:
if M1 finds the job needs another path, a PR changes the mode. Revisit if a Debian host
is wanted, if `claude-svc` needs mirror reads, or when per-job folders are designed (M1).
