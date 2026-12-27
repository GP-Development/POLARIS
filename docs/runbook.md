---
doc_id: runbook
title: "Runbook"
status: authoritative
owns: How the owner sets up, hardens and recovers the host, step by step, and checks the public repository
update_when: A setup, recovery or operations step changes, or a file under deploy/system or the history scan changes
depends_on: []
governs: [deploy/system/**, scripts/scan_history.py]
---

# POLARIS runbook

How to build, operate and recover the POLARIS host. It is written for a person who types
the commands. Sections are added as the build steps land.

## Host hardening (M0)

This section covers the Stage P host checks and the first part of M0 in
`docs/plan/roadmap.md`: users, folders, SSH, firewall, automatic-update policy,
PostgreSQL, the egress proxy, the egress firewall rule, the job sandbox unit, the
pinned Claude Code install, the agent's one-time login and the ops agent's fixed commands. It works
on any provider. It contains nothing about one provider.

You do every step yourself, as **admin**, over SSH. An agent never holds a sudo shell on
the host (`docs/process/session-loop.md`). The config files that these steps install are
in `deploy/system/` and were reviewed in a pull request. You copy them. You do not type
or paste config by hand, so what you run is what was reviewed.

### Before you start

**Target.** A RHEL-compatible 9 host (RHEL, Rocky Linux or AlmaLinux), freshly built, with
one admin account that you reach by SSH key. Why this choice: ADR 0002. SELinux must be
`Enforcing`. This runbook never turns it off or to permissive mode. If a step is blocked
by SELinux, stop and read the denial (`sudo ausearch -m avc -ts boot`). Do not work
around it.

**Fictional values.** This page uses made-up names. Replace them with your own when you
type, and never write your real values into this repository (invariant S12).

| Written here | Means |
| --- | --- |
| `example-host` | the name or address you use to reach the host |
| `admin` | the admin account you log in as |
| `owner@example.com` | a label for your key (the comment on the key file) |
| `<admin-public-key>` | the whole public key line of the admin key pair |
| `<owner-public-key>` | the whole public key line of the ops-agent key pair |
| `example-project` | a project POLARIS will manage later (not used in M0) |

**Your computer.** Commands for your own computer are given twice: `bash` for Linux
and macOS, and `powershell` for Windows 11. Run one of the two, never both. Commands
for the host are `bash` only. On Windows you need Git and the OpenSSH Client (check
with `ssh -V`); you do not need Git Bash (ADR 0014).

**Requirements you meet with your provider.** The runbook only states what is needed.
Do this with your provider, using its own tools:

- The cloud firewall (the provider's network rules for the host) allows inbound 22 only.
- You can take a snapshot or image of the boot disk, and you can restore from it.
- You can reach the host if SSH breaks (a console or a rescue mode). Try it once before
  step 12. If you cannot, do not do step 12.
- Backup credentials (used from a later milestone) can create objects but not read or
  delete them. Nothing in M0 needs them yet.

**Secrets.** M0 creates one secret: the agent's model login (step 16), a file that only
`claude-svc` can read. Later, POLARIS's own secrets are files in `/etc/polaris/secrets`.
Secrets are never in environment variables, shell history or chat.

**Two keys, never one.** Make two key pairs on your own computer: one for the admin
account (step 3) and a separate one for ops-agent (step 11). Never reuse the admin key
for ops-agent. Only the public halves go to the host. A private key never leaves your
computer.

**Copy the reviewed files to the host.** On your computer, from the root of your checkout
of this repository, make a checksum list, copy the folder and the list, then check them
on the host. A mismatch means a file changed on the way. Stop and find out why.

The files must have Linux (LF) line endings. `.gitattributes` makes Git check them out
that way. A clone made before that file existed may still have Windows (CRLF) endings,
and the checksum cannot show it, because the list is made from your own copy. If in
doubt, clone again. Do not convert the files by hand, here or on the host. If
`polaris-deploy` is already on the host from an earlier try, rename it there first.

On Linux or macOS, this must print nothing:

```bash
grep -rl $'\r' deploy/system
```

Then:

```bash
( cd deploy/system && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum ) > polaris-system.sha256
ssh admin@example-host 'mkdir -p ~/polaris-deploy'
scp -r deploy/system admin@example-host:polaris-deploy/
scp polaris-system.sha256 admin@example-host:polaris-deploy/
```

On Windows (PowerShell):

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $list = Join-Path $PWD.ProviderPath 'polaris-system.sha256'
    if (Test-Path $list) { Remove-Item $list }
    $root = (Resolve-Path 'deploy/system').ProviderPath
    $lines = foreach ($file in Get-ChildItem $root -Recurse -File -Force) {
        if ([IO.File]::ReadAllBytes($file.FullName) -contains 13) {
            throw "Windows line endings in $($file.FullName). Stop and clone again."
        }
        $name = $file.FullName.Substring($root.Length + 1).Replace('\', '/')
        $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        "$($hash.ToLowerInvariant())  ./$name"
    }
    [IO.File]::WriteAllText($list, ($lines -join "`n") + "`n")
    ssh admin@example-host 'mkdir -p ~/polaris-deploy'
    if ($LASTEXITCODE) { throw 'The connection failed. Nothing was copied.' }
    scp -r deploy/system admin@example-host:polaris-deploy/
    if ($LASTEXITCODE) { throw 'Copying the folder failed.' }
    scp polaris-system.sha256 admin@example-host:polaris-deploy/
    if ($LASTEXITCODE) { throw 'Copying the checksum list failed.' }
}
```

On the host, in every new session, set the folder name once, then check:

```bash
D="$HOME/polaris-deploy/system"
( cd "$D" && sha256sum -c ../polaris-system.sha256 )
getenforce
```

Every file should say `OK`, and `getenforce` should print `Enforcing`.

**How to use each step.** Read the whole step first. Run the commands. Run the Verify
commands and compare with the Expected output. If it differs, stop. Do not go on to the
next step until it matches. Steps marked STOP AND CHECK can lock you out, so keep a
second session open.

### Run the steps with the script (optional)

`deploy/system/bootstrap/setup-host.sh` runs the same commands as the steps below, one
block at a time. It is a convenience, not a replacement: **this runbook stays the
authority**, and you still read each step first (ADR 0011). The script copies every command
block and every Verify block of every step, word for word, and a test
(`tests/unit/test_setup_script_sync.py`) fails if the two differ. So when you change a
command or a Verify block here, change it in the script in the same PR.

It is already on the host: it is in `deploy/system/`, which you copied above. Run the
checksum check from "Before you start" by hand first, then run it from the copy on the host
(never as root; it calls `sudo` itself). Start it with `bash`, because a copy made from
Windows loses the executable bit:

```bash
bash "$D/bootstrap/setup-host.sh" --dry-run
bash "$D/bootstrap/setup-host.sh"
```

What it does, and what it refuses:

- It shows each block, then asks: run, skip or quit. It never runs a block you were not shown.
- After a step's commands it offers the step's Verify block and asks whether the output
  matches **Expected output**. Answer no and it stops, as this runbook says to.
- Blocks for your own computer (making keys, copying a public key, and the checks that log
  in to the host from outside) or that need a key line only you hold are printed and
  **never run**. You do them, then press Enter (and, for a check, say whether it matched).
- In a step marked STOP AND CHECK, it makes you type `second-session-ok` before every
  command block it runs, and at the end of step 3, where you do the work yourself. Before
  step 1 it makes you type `snapshot-ready`. Read the step first.
- A **command** block stops at its first failing command, and the script asks whether to go
  on. It does not undo anything. Use the step's Undo.
- After step 4's commands it asks whether a reboot is required. If you say yes it stops; reboot,
  then run `--from 4` (step 4 is safe to run again).
- A **Verify** block runs to its end, as it would in your own shell, because some of its
  commands must fail: a refused connection is the proof that a control works. So the script
  does not judge a check. Read all of the output and compare it (ADR 0017).
- It refuses to run as root, off a RHEL-compatible 9 host, with SELinux not `Enforcing`
  (it never changes SELinux), outside the copy under `$D/bootstrap/`, or if the files differ
  from the checksum list.
- `--dry-run` prints every block and runs nothing, on any machine. `--verify` runs only the
  Verify blocks (the Final check below; step 1's check only passes on a clean host). It
  judges nothing, and its exit status does not tell you that a check passed. It leaves out
  step 14's check B, because that one starts a job unit.
  `--only N` works on step N only. `--from N` works on step N and every step after it.
- After step 8's commands it asks you to restart the host (`sudo systemctl reboot`) and
  stops. After the restart, run `--verify --only 8`, compare the output with **Expected
  output** yourself (`--verify` does not ask), and carry on with `--from 9`.
- `--from N` keeps the same checks, prompts and STOP AND CHECK confirmations. It does not
  run or check any earlier step, so it never counts one as passed.

Run the dry run before you trust the script, and run it for real first on a host you can
restore from the step 1 snapshot. Whether a real run works on the host is not proven by
CI: the privileged steps cannot run there.

### Step 1 — Take a snapshot of the clean boot disk (Stage P)

**What and why**

A snapshot is a copy of the boot disk that you can go back to. Take it now, on the clean
host, before you change anything. It protects you from your own mistakes: if a later step
locks you out or breaks the host, you restore this copy instead of rebuilding. Without it,
a bad firewall rule or SSH change could mean starting over.

Name it so you can find it, for example `example-host-clean-boot`. The first `dnf upgrade`
(step 4) is the first change, so the snapshot must be done before it.

**Commands (run as admin)**

Do this with your provider: use its snapshot or image feature on the boot disk. There is
nothing to install on the host. Record what you snapshotted:

```bash
hostnamectl --static
. /etc/os-release && echo "$PRETTY_NAME"
date -u +%Y-%m-%dT%H:%MZ
```

**Verify**

Check in your provider's tools that the snapshot shows as available, not still creating.
Then confirm the host really is clean, so the snapshot is a true "before" copy. None of
the four POLARIS users may exist yet:

```bash
getent passwd polaris claude-svc ops-agent polaris-proxy; echo "exit=$?"
```

**Expected output**

```text
exit=2
```

Exit code 2 means none of the names was found. If you see any user, the host is not
clean. Take the snapshot of a clean host instead.

**Undo**

Delete the snapshot with your provider. Nothing changed on the host.

### Step 2 — Check cgroup v2 (Stage P)

**What and why**

Linux control groups limit how much memory and time a job may use. The job unit built in
a later step relies on version 2 of them (`MemoryMax`, `RuntimeMaxSec`). If the host runs
version 1, those limits would not work as designed and a runaway job could use the whole
machine. This check only reads. It changes nothing.

**Commands (run as admin)**

```bash
grep cgroup /proc/mounts
```

**Verify**

```bash
stat -fc %T /sys/fs/cgroup
```

**Expected output**

```text
cgroup2fs
```

If you see `tmpfs`, the host uses version 1. Stop. Do not continue until the host runs
version 2 (RHEL-compatible 9 does by default, so this means something is different about
your image). Ask before you go on.

**Undo**

Nothing to undo. This step only reads.

### Step 3 — Prove the admin path and add a separate admin key

**What and why**

Every later step can break SSH. Before any of them, prove that you can get in by two
independent routes and that admin can use `sudo`. You add a second key to the admin
account, a key pair made only for admin. The key you were given when the host was built
stays in place, so you always have the old way in.

The admin account keeps whatever `sudo` setting the image shipped. This step does not
change it (ADR 0002). Passworded `sudo` is a possible later hardening.

**STOP AND CHECK**

Do not continue until a second session, opened from a new terminal on your computer,
logs in with the new admin key. Leave your first session open the whole time.

**Commands (run as admin)**

On your computer (not on the host), make the admin key pair. Give it a passphrase:

```bash
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/example-host-admin -C owner@example.com
```

On Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
ssh-keygen -t ed25519 -a 64 -f "$HOME\.ssh\example-host-admin" -C owner@example.com
```

Print the public half (the file ending in `.pub`) and copy that one line. Never copy the
file without `.pub`:

```bash
cat ~/.ssh/example-host-admin.pub
```

On Windows (PowerShell):

```powershell
Get-Content "$HOME\.ssh\example-host-admin.pub"
```

On the host, in your existing session, add that line. Put it between the quotes where
`<admin-public-key>` is:

```bash
mkdir -p ~/.ssh && chmod 0700 ~/.ssh
printf '%s\n' '<admin-public-key>' >> ~/.ssh/authorized_keys
chmod 0600 ~/.ssh/authorized_keys
sudo restorecon -Rv "$HOME/.ssh"
sudo true && echo sudo-ok
```

**Verify**

From a new terminal on your computer, with the first session still open:

```bash
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes admin@example-host 'echo admin-path-ok; id -un'
```

On Windows (PowerShell):

```powershell
ssh -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes admin@example-host 'echo admin-path-ok; id -un'
```

**Expected output**

```text
admin-path-ok
admin
```

The first session printed `sudo-ok` earlier (it may have asked for a password first,
depending on your image).

**Undo**

Remove only the line you added. Replace `KEYDATA` with the long middle part of the new
key. Your original key is not touched:

```bash
sed -i '\#KEYDATA#d' ~/.ssh/authorized_keys
```

### Step 4 — Update the system by hand and keep the update timers masked

**What and why**

Updates close known holes. POLARIS runs jobs, and an update that restarts a service in
the middle of a job could break the job or weaken a control. Nothing at M0 knows whether a
job is running. So you run updates yourself, between tasks, and the automatic timers stay
off. You chose to take all updates, not only security ones, including the proxy, SSH,
firewall and database packages (ADR 0004). That means any update can change the cage, so
you re-check after each one.

The `dnf-automatic` package is installed only so its reviewed settings file is in place
for later. Its timers are **masked**, which means systemd refuses to start them, even by
accident. The file says `apply_updates = no`, so even if a timer were unmasked by habit it
would only download.

Required follow-up (ADR 0004): build an update that runs on its own only while no job is
running, then unmask a timer. Until it exists, updates are your job.

Before the first upgrade, the clean snapshot from step 1 must exist. After the first
successful update, take a fresh snapshot, and check once a month that you still can.

**Commands (run as admin)**

Check that no job is running. It must print `0`:

```bash
systemctl list-units --no-legend 'polaris-job@*' | wc -l
```

Then update and set up the dormant settings:

```bash
sudo dnf -y upgrade
sudo dnf -y install dnf-automatic dnf-utils
sudo install -o root -g root -m 0644 "$D/dnf-automatic/automatic.conf" /etc/dnf/automatic.conf
sudo systemctl mask dnf-automatic.timer dnf-automatic-install.timer dnf-automatic-download.timer dnf-automatic-notifyonly.timer
sudo needs-restarting -r || test $? -eq 1
```

The last command exits 1 when a reboot is needed; the line above treats only that as normal.
If it says a reboot is needed, reboot now, before any hardening, then log
in again with the admin key from step 3 and set `D` again.

After every future `dnf upgrade`: run again the Verify commands of steps 7 to 14, 17 and 18.

The ops agent can install security updates only with a permit that you make (step 17,
ADR 0023). The rules above still apply: take a snapshot first and check the result.

**Verify**

```bash
systemctl is-enabled dnf-automatic.timer dnf-automatic-install.timer dnf-automatic-download.timer dnf-automatic-notifyonly.timer
grep -E '^(upgrade_type|apply_updates|reboot)' /etc/dnf/automatic.conf
```

**Expected output**

```text
masked
masked
masked
masked
upgrade_type = default
apply_updates = no
reboot = never
```

**Undo**

You cannot undo an upgrade except by restoring the snapshot. To undo the rest:

```bash
sudo systemctl unmask dnf-automatic.timer dnf-automatic-install.timer dnf-automatic-download.timer dnf-automatic-notifyonly.timer
sudo dnf -y remove dnf-automatic
```

### Step 5 — Create users and groups

**What and why**

POLARIS splits its work across separate accounts so that a mistake or attack in one cannot
use the rights of another. The accounts:

- `polaris` runs the orchestrator. No login shell.
- `claude-svc` runs the coding agent's jobs. No login shell. It is in group `polaris-job`
  only. It is **not** in `polaris`, so it cannot read what `polaris` owns (invariant S1).
- `polaris-proxy` runs the egress proxy. No login shell.
- `ops-agent` is the account the ops agent logs into. It has a login shell, because a
  terminal needs one, but its password is locked, so a key is the only way in.

Groups: `polaris-read` (will read the mirrors; empty for now, ADR 0002) and `polaris-job`
(holds `claude-svc`; reads each job's `in/` folder later). Without this split, the agent
would run as the same user that holds the secrets.

**Commands (run as admin)**

```bash
getent group polaris-read >/dev/null || sudo groupadd --system polaris-read
getent group polaris-job >/dev/null || sudo groupadd --system polaris-job
getent passwd polaris >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/polaris --create-home --shell /sbin/nologin polaris
getent passwd claude-svc >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/claude-svc --create-home --shell /sbin/nologin --groups polaris-job claude-svc
getent passwd polaris-proxy >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/polaris-proxy --no-create-home --shell /sbin/nologin polaris-proxy
getent passwd ops-agent >/dev/null || sudo useradd --user-group --create-home --shell /bin/bash ops-agent
sudo passwd -l ops-agent
sudo chmod 0700 /var/lib/polaris /var/lib/claude-svc
```

**Verify**

```bash
getent passwd polaris claude-svc ops-agent polaris-proxy | cut -d: -f1,6,7
id -nG claude-svc
getent group polaris-read polaris-job | cut -d: -f1,4
sudo passwd -S ops-agent | cut -d' ' -f1,2
```

**Expected output**

```text
polaris:/var/lib/polaris:/sbin/nologin
claude-svc:/var/lib/claude-svc:/sbin/nologin
ops-agent:/home/ops-agent:/bin/bash
polaris-proxy:/var/lib/polaris-proxy:/sbin/nologin
claude-svc polaris-job
polaris-read:
polaris-job:claude-svc
ops-agent LK
```

`polaris-read:` ends with nothing after the colon, which means the group has no members.
`LK` means the password is locked.

**Undo**

```bash
sudo userdel -r ops-agent
sudo userdel -r claude-svc
sudo userdel -r polaris
sudo userdel polaris-proxy
sudo groupdel polaris-job
sudo groupdel polaris-read
```

### Step 6 — Create the folders and set their modes

**What and why**

Folder permissions are how the accounts stay apart. They are the main wall for S1: the
agent account cannot even enter the folder that will hold secrets, so it cannot read them.

| Folder | Owner and group | Mode | Why |
| --- | --- | --- | --- |
| `/srv/polaris` | polaris:polaris | 0711 | Others may walk through it but not list it. Needed so `claude-svc` can reach its own job folder later. |
| `/srv/polaris/mirrors` | polaris:polaris-read | 2750 | polaris writes, polaris-read reads. The leading 2 makes new files keep the group. |
| `/srv/polaris/jobs` | polaris:polaris-job | 0750 | polaris writes, `claude-svc` (in polaris-job) can only read and enter. Per-job write access is set up when jobs exist (M1). |
| `/var/log/polaris` | polaris:polaris | 0750 | Logs only polaris reads. |
| `/etc/polaris` | root:polaris | 0750 | Config that you manage as admin (root) and polaris reads. `claude-svc` cannot enter. |
| `/etc/polaris/secrets` | polaris:polaris | 0700 | Secrets will live here as 0600 files owned by polaris. No secret file is created now. |

**Commands (run as admin)**

```bash
sudo install -d -o polaris -g polaris -m 0711 /srv/polaris
sudo install -d -o polaris -g polaris-read -m 2750 /srv/polaris/mirrors
sudo install -d -o polaris -g polaris-job -m 0750 /srv/polaris/jobs
sudo install -d -o polaris -g polaris -m 0750 /var/log/polaris
sudo install -d -o root -g polaris -m 0750 /etc/polaris
sudo install -d -o polaris -g polaris -m 0700 /etc/polaris/secrets
sudo restorecon -Rv /srv/polaris /var/log/polaris /etc/polaris
```

**Verify**

```bash
sudo stat -c '%a %U:%G %n' /srv/polaris /srv/polaris/mirrors /srv/polaris/jobs /var/log/polaris /etc/polaris /etc/polaris/secrets
sudo ls -A /etc/polaris/secrets && echo secrets-listed
sudo -u claude-svc ls /etc/polaris/secrets 2>&1
```

**Expected output**

```text
711 polaris:polaris /srv/polaris
2750 polaris:polaris-read /srv/polaris/mirrors
750 polaris:polaris-job /srv/polaris/jobs
750 polaris:polaris /var/log/polaris
750 root:polaris /etc/polaris
700 polaris:polaris /etc/polaris/secrets
secrets-listed
ls: cannot access '/etc/polaris/secrets': Permission denied
```

`secrets-listed` with no file name above it means the folder exists and is empty. The last line is an early sign that S1 will
hold. The real S1 test is the M0 exit test.

**Undo**

These folders are empty now, so removing them loses nothing. After secrets or data
exist, do not use this undo. Restore from backup instead.

```bash
sudo rmdir /etc/polaris/secrets /etc/polaris /var/log/polaris /srv/polaris/jobs /srv/polaris/mirrors /srv/polaris
```

### Step 7 — Install PostgreSQL 16 on the Unix socket only

**What and why**

POLARIS keeps its state in PostgreSQL. The database must be reachable only by the
orchestrator, on the machine, with no network port at all:

- `listen_addresses = ''` opens no network port.
- The socket is mode 0770, group `polaris`. Only the `postgres` and `polaris` accounts can
  open it. `claude-svc` and `ops-agent` are refused before any login.
- Peer authentication asks the operating system who is connecting, so no password exists.
  A map allows only the OS user `polaris` to act as the database role `polaris_rw`.
- The last rule in `pg_hba.conf` rejects everyone else.

You create that one role and nothing else. No database and no schema yet: those are
M1's `0001_init.sql`. (M1 must not create `polaris_rw` again, because it already exists.)
The `postgres` OS user joins group `polaris` so the server may give the socket that group.
Without this step, the database could be reached by any local program, or by the network
after one mistake.

**Commands (run as admin)**

```bash
cd /tmp
sudo dnf -y module enable postgresql:16
sudo dnf -y install postgresql-server
sudo test -f /var/lib/pgsql/data/PG_VERSION || sudo postgresql-setup --initdb
sudo usermod -aG polaris postgres
sudo -u postgres cp -pn /var/lib/pgsql/data/pg_hba.conf /var/lib/pgsql/data/pg_hba.conf.orig
sudo -u postgres cp -pn /var/lib/pgsql/data/pg_ident.conf /var/lib/pgsql/data/pg_ident.conf.orig
sudo install -o postgres -g postgres -m 0640 "$D/postgresql/polaris.conf" /var/lib/pgsql/data/polaris.conf
sudo install -o postgres -g postgres -m 0600 "$D/postgresql/pg_hba.conf" /var/lib/pgsql/data/pg_hba.conf
sudo install -o postgres -g postgres -m 0600 "$D/postgresql/pg_ident.conf" /var/lib/pgsql/data/pg_ident.conf
sudo grep -qxF "include 'polaris.conf'" /var/lib/pgsql/data/postgresql.conf || echo "include 'polaris.conf'" | sudo -u postgres tee -a /var/lib/pgsql/data/postgresql.conf
sudo restorecon -Rv /var/lib/pgsql/data
sudo systemctl enable --now postgresql
sudo -u postgres psql -X -Atc "select 1 from pg_roles where rolname = 'polaris_rw'" | grep -x 1 || sudo -u postgres psql -v ON_ERROR_STOP=1 -f - < "$D/postgresql/01-create-role.sql"
```

**Verify**

```bash
cd /tmp
L="$(sudo ss -H -ltn 'sport = :5432')" && printf '%s' "$L" | awk 'END {print NR}'
sudo stat -c '%a %U:%G' /run/postgresql/.s.PGSQL.5432
sudo -u postgres psql -X -Atc "select rolname||'|'||rolsuper||'|'||rolcreatedb||'|'||rolcreaterole||'|'||rolreplication||'|'||rolbypassrls||'|'||rolcanlogin from pg_roles where rolname !~ '^pg_' order by 1"
sudo -u postgres psql -X -Atc "select string_agg(datname, ',' order by datname) from pg_database where not datistemplate"
sudo -u polaris psql -X -h /run/postgresql -d postgres -U polaris_rw -Atc 'select current_user'
sudo -u claude-svc psql -X -h /run/postgresql -d postgres -U polaris_rw -c 'select 1' 2>&1 | head -n 1
sudo ausearch -m avc -ts boot 2>&1
```

**Expected output**

```text
0
770 postgres:polaris
polaris_rw|false|false|false|false|false|true
postgres|true|true|true|true|true|true
postgres
polaris_rw
psql: error: connection to server on socket "/run/postgresql/.s.PGSQL.5432" failed: Permission denied
<no matches>
```

Reading it: no network listener (`0`); the socket is 0770 postgres:polaris; `polaris_rw`
has no extra rights; only the built-in `postgres` database exists; `polaris` can connect
as `polaris_rw`; `claude-svc` is refused; and SELinux logged no denial (`<no matches>`).

**Undo**

This is safe only now, while the database holds no data. After M1, use backups instead.

```bash
sudo systemctl disable --now postgresql
sudo gpasswd -d postgres polaris
sudo dnf -y remove postgresql-server
sudo rm -rf /var/lib/pgsql/data
```

### Step 8 — Install Squid as the egress proxy

**What and why**

The coding agent must reach the model service and nothing else. Squid is the one door. It
listens on `127.0.0.1:3128` only, runs as `polaris-proxy` (not root), and allows only
`CONNECT` (an HTTPS tunnel) to port 443 for three exact names: `api.anthropic.com`,
`claude.ai` and `platform.claude.com`. No wildcards, no sub-domains, no raw IP addresses.
Everything else is refused, and each refusal is written to `/var/log/squid/access.log`.

This protects your code and secrets from an agent that is tricked or compromised: it
cannot send them to any other server. Without it, the agent could post data anywhere.
The nftables rule in step 10 is the second wall for an agent that ignores the proxy.

This step also installs a very small SELinux policy module,
`selinux/polaris_squid_nnp.cil` (ADR 0015). SELinux keeps Squid in its own confined
domain, `squid_t`. The service sets `NoNewPrivileges=yes`, and then SELinux refuses that
move unless policy allows it. The module holds one rule that allows exactly this move
from systemd's domain (`init_t`). It does not turn SELinux off or make any domain
permissive. Without it Squid does not start. `semodule` is part of the base system, so
nothing new is installed for it, and the module stays across reboots.

The Squid package assumes its own user, `squid`, and POLARIS does not use it (ADR 0016).
Two of its files are replaced:

- `tmpfiles.d/squid.conf`: the package's version gives the log folder back to `squid` at
  every restart, and then Squid cannot open its log. Ours names `polaris-proxy` and also
  repairs the files inside, which a package upgrade hands to `squid`.
- `logrotate/squid`: rotation now asks systemd to signal Squid, not `squid -k rotate`.

`cp -pn` never overwrites a file, so you can run this block again and the backups of the
package's own files stay originals.

**Commands (run as admin)**

```bash
sudo dnf -y install squid
sudo cp -pn /etc/squid/squid.conf /etc/squid/squid.conf.orig
sudo cp -pn /etc/logrotate.d/squid /etc/squid/logrotate.squid.orig
sudo install -o root -g root -m 0644 "$D/tmpfiles.d/squid.conf" /etc/tmpfiles.d/squid.conf
sudo systemd-tmpfiles --create squid.conf
sudo install -o root -g polaris-proxy -m 0640 "$D/squid/squid.conf" /etc/squid/squid.conf
sudo install -d -o root -g root -m 0755 /etc/systemd/system/squid.service.d
sudo install -o root -g root -m 0644 "$D/squid/squid.service.d/10-polaris-proxy.conf" /etc/systemd/system/squid.service.d/10-polaris-proxy.conf
sudo install -o root -g root -m 0644 "$D/logrotate/squid" /etc/logrotate.d/squid
sudo restorecon -Rv /etc/squid /var/log/squid /var/spool/squid /etc/tmpfiles.d/squid.conf /etc/logrotate.d/squid
sudo squid -k parse -f /etc/squid/squid.conf
sudo semodule -i "$D/selinux/polaris_squid_nnp.cil"
sudo systemctl daemon-reload
sudo systemctl enable --now squid
```

**Verify**

**Restart the host first** (`sudo systemctl reboot`, then log in again). A problem with
folder ownership only shows after a restart. Then run:

```bash
test "$(stat -c %Y /etc/tmpfiles.d/squid.conf)" -lt "$(date -d "$(uptime -s)" +%s)" && echo rebooted-since-install
sudo stat -c '%a %U:%G %n' /run/squid /var/log/squid /var/spool/squid
sudo stat -c '%U:%G %n' /var/log/squid/access.log /var/log/squid/cache.log
ps -eo user:20=,comm= | awk '$2 ~ /squid/ {print $1}' | sort -u
ps -eZ | awk '$NF ~ /squid/ {print $1}' | sort -u
sudo semodule -l | grep -x polaris_squid_nnp
sudo ss -H -ltn 'sport = :3128' | awk '{print $4}'
curl -sS -o /dev/null -w 'allowed %{http_connect}\n' -x http://127.0.0.1:3128 https://api.anthropic.com/
for url in https://example.com/ https://api.anthropic.com:8443/ https://192.0.2.1/; do curl -sS -o /dev/null -w 'denied %{http_connect}\n' -x http://127.0.0.1:3128 "$url" 2>/dev/null || true; done
curl -sS -o /dev/null -w 'plain-http %{http_code}\n' -x http://127.0.0.1:3128 http://api.anthropic.com/
sudo tail -n 5 /var/log/squid/access.log | grep -c TCP_DENIED
sudo systemctl kill --kill-who=main -s USR1 squid.service
sleep 1; systemctl is-active squid
{ sudo logrotate -d /etc/logrotate.d/squid 2>&1 || true; } | grep -E '^(error:|considering log )' | grep -v '^error: error opening state file .*: No such file or directory$'
sudo ausearch -m avc -ts boot 2>&1
```

**Expected output**

```text
rebooted-since-install
750 polaris-proxy:polaris-proxy /run/squid
770 polaris-proxy:root /var/log/squid
750 polaris-proxy:polaris-proxy /var/spool/squid
polaris-proxy:polaris-proxy /var/log/squid/access.log
polaris-proxy:polaris-proxy /var/log/squid/cache.log
polaris-proxy
system_u:system_r:squid_t:s0
polaris_squid_nnp
127.0.0.1:3128
allowed 200
denied 403
denied 403
denied 403
plain-http 403
4
active
considering log /var/log/squid/access.log
considering log /var/log/squid/cache.log
<no matches>
```

Reading it: the host has restarted since the step's files were installed; the folders and
logs still belong to `polaris-proxy` (the log folder's group is `root`, so that logrotate
can rename files); Squid runs as `polaris-proxy`, in the `squid_t` SELinux domain, with
the module installed; it listens on loopback only; the allowed name works; a different
host, a wrong port and a raw IP are refused with 403; plain HTTP is refused; the last
requests hold four denials; Squid stays up when told to reopen its logs; a dry run of
logrotate looks at both logs and reports no error (any `error:` line is shown; the one
about a state file that does not exist yet is left out, because logrotate writes that file
on its first run); and SELinux logged no denial. If `rebooted-since-install` is
missing, restart the host and run Verify again.

The dry run and the signal do not show that the weekly timer may do the same under
SELinux. After the first weekly rotation, look at `journalctl -u logrotate` and
`sudo ausearch -m avc -ts recent`.

**If Squid failed to start with an earlier version of this step** (`ausearch` shows
`nnp_transition` denied, or Squid says it cannot open `access.log`), your files are
already in place. Copy the current `deploy/system` and a new checksum list to the host
("Before you start"), and check that the backup of the config is still the original: this
must print `0`.

```bash
sudo grep -c 'POLARIS egress proxy' /etc/squid/squid.conf.orig
```

Then run this step's commands again, restart the host and run Verify. The restart also
clears old denials from `ausearch -ts boot`.

If Squid still does not start, stop and keep the output of `ausearch` and of
`sudo journalctl -u squid -b`. Do not add rules from `audit2allow`, and do not make
anything permissive.

If `allowed` shows 503 instead of 200, the host has no outbound internet. That is a
network problem to fix with your provider, not a Squid problem.

**Undo**

```bash
sudo systemctl disable --now squid
sudo semodule -r polaris_squid_nnp
sudo rm /etc/systemd/system/squid.service.d/10-polaris-proxy.conf
sudo cp -p /etc/squid/squid.conf.orig /etc/squid/squid.conf
sudo cp -p /etc/squid/logrotate.squid.orig /etc/logrotate.d/squid
sudo rm /etc/tmpfiles.d/squid.conf
sudo chown -R squid:squid /var/log/squid /var/spool/squid
sudo systemd-tmpfiles --create squid.conf
sudo systemctl daemon-reload
```

### Step 9 — Allow inbound SSH only with the host firewall (firewalld)

**What and why**

The host firewall decides which connections may reach the host. After this step only
port 22 (SSH) is open. This protects the host from anyone scanning for open services
(invariant S9). Without it, any service that starts listening later, by mistake or by
an update, would be reachable from the network. This is the host's own firewall. It is a
second layer under the provider's cloud firewall, which you set separately with your
provider (inbound 22 only).

You change the running rules first. Running rules are lost on reboot or on
`firewall-cmd --reload`, so a mistake can be cleared that way. Only when your second
session still works do you save them as permanent.

Heads-up: images often also allow `dhcpv6-client` and `cockpit`. This step removes
everything except SSH. If your provider gives the host its IPv6 address by DHCPv6, ask
your provider before removing `dhcpv6-client`, because removing it can lose that address
when the lease renews.

**STOP AND CHECK**

This step can lock you out. Before you run it: keep your first session open; know that
the commands stop without changing a rule if an active zone is not `public` (do not edit
the zone name to get past this; ask first); and know how to reach the host
from the provider's console. Open a second session after the runtime change and check it
works before you run the permanent block. If the second session fails, run
`sudo firewall-cmd --reload` in the first session. If you have lost both, reboot from the
provider's console (runtime-only changes vanish on reboot).

**Commands (run as admin)**

First block, runtime only. Check the zone, then change the running rules:

```bash
sudo dnf -y install firewalld
sudo systemctl enable --now firewalld
sudo firewall-cmd --get-active-zones
if sudo firewall-cmd --get-active-zones | awk '/^[^ \t]/ && $1 != "public" {bad = 1} END {exit bad}'; then
  sudo firewall-cmd --zone=public --add-service=ssh
  for s in $(sudo firewall-cmd --zone=public --list-services); do [ "$s" = ssh ] || sudo firewall-cmd --zone=public --remove-service="$s"; done
  for p in $(sudo firewall-cmd --zone=public --list-ports); do sudo firewall-cmd --zone=public --remove-port="$p"; done
else
  echo 'STOP: an active zone is not public. No rule was changed.'; false
fi
```

Now open a new terminal and log in again with the admin key (step 3's Verify command). Only
if that works, run the second block to save the rules:

```bash
sudo firewall-cmd --runtime-to-permanent
```

**Verify**

```bash
sudo firewall-cmd --zone=public --list-services
sudo firewall-cmd --zone=public --list-ports | wc -c
sudo firewall-cmd --zone=public --list-rich-rules | wc -c
sudo firewall-cmd --permanent --zone=public --list-services
sudo firewall-cmd --get-active-zones | awk '/^[^ \t]/ {print $1}'
```

**Expected output**

```text
ssh
1
1
ssh
public
```

The two `1` lines mean there are no open ports and no rich rules (an empty list is one
newline). The last `ssh` is the saved copy. If it still shows the old list, you have not
run the second block yet. The last line lists the active zones; it must be `public` only.
If the commands printed `STOP`, your interface is in another zone and nothing was changed:
ask before you go on. An outside port scan, `S9`, is part of the M0 exit test.

**Undo**

Before the second block: `sudo firewall-cmd --reload`. After it, add back what you
removed, for example:

```bash
sudo firewall-cmd --permanent --zone=public --add-service=dhcpv6-client
sudo firewall-cmd --reload
```

### Step 10 — Block agent egress with nftables

**What and why**

The proxy only helps if the agent must use it. This rule makes that true. It matches
every outbound packet from the `claude-svc` user. The only thing it lets through is TCP
to `127.0.0.1` port 3128, the proxy. Everything else from that user is dropped: other
addresses, IPv6, UDP, DNS, all of it (invariant S2). Without it, an agent that ignored the
proxy setting could connect straight to any server and send data out.

It is narrower than "everything on localhost". The local DNS service (`127.0.0.53`) is
also localhost, and allowing all of loopback would leave a way to carry data out in DNS
names (ADR 0003).

The rule file declares and rebuilds only its own table, `inet polaris_egress`. It never
flushes the whole rule set, so firewalld's rules from step 9 stay untouched. A small unit
of its own loads it at every boot, because the distro's `nftables` service flushes every
rule when it stops.

**STOP AND CHECK**

The rule only matches the `claude-svc` user, so it cannot cut your session unless the user
number is wrong. Keep your first session open and a second session ready in another terminal. Load it at runtime
first, check the user number, test, and only then make it permanent. The number nft shows
must equal `id -u claude-svc`, and must not be 0 and must not be your own admin number.
If anything looks wrong, run `sudo nft delete table inet polaris_egress`.

**Commands (run as admin)**

First block, runtime only. Check the file, then load it:

```bash
sudo dnf -y install nftables
sudo install -d -o root -g root -m 0755 /etc/nftables
sudo install -o root -g root -m 0644 "$D/nftables/polaris-egress.nft" /etc/nftables/polaris-egress.nft
sudo nft -c -f /etc/nftables/polaris-egress.nft
sudo nft -f /etc/nftables/polaris-egress.nft
```

After Verify passes, run the second block to load it at every boot:

```bash
sudo install -o root -g root -m 0644 "$D/nftables/polaris-egress.service" /etc/systemd/system/polaris-egress.service
sudo restorecon -v /etc/systemd/system/polaris-egress.service /etc/nftables/polaris-egress.nft
sudo systemctl daemon-reload
sudo systemctl enable --now polaris-egress.service
```

**Verify**

```bash
sudo nft list table inet polaris_egress
test "$(sudo nft -n list chain inet polaris_egress output | grep -o 'skuid [0-9]*' | sort -u)" = "skuid $(id -u claude-svc)" && echo uid-matches
sudo -u claude-svc curl -sS --max-time 5 -o /dev/null https://api.anthropic.com/ 2>&1 | head -n 1
sudo -u claude-svc curl -sS -o /dev/null -w 'via-proxy %{http_connect}\n' -x http://127.0.0.1:3128 https://api.anthropic.com/
sudo nft list chain inet polaris_egress output | grep -c 'counter packets [1-9]'
systemctl is-enabled polaris-egress.service
systemctl is-active polaris-egress.service
```

**Expected output**

```text
table inet polaris_egress {
	chain output {
		type filter hook output priority filter; policy accept;
		meta skuid <UID> oifname "lo" ip daddr 127.0.0.1 tcp dport 3128 accept
		meta skuid <UID> limit rate 5/minute burst 5 packets log prefix "polaris-egress-drop "
		meta skuid <UID> counter packets 0 bytes 0 drop
	}
}
uid-matches
curl: (N) ...
via-proxy 200
1
enabled
active
```

`<UID>` is the number that `id -u claude-svc` prints. `curl: (N) ...` is any curl error:
the direct attempt must fail, and the exact text depends on your resolver (usually `(6)`
could not resolve, or `(28)` timed out). The `1` means the drop rule counted at least one
packet. Until you have run the second block, the last two lines are `disabled` or empty, and
`inactive`.

**Then restart the host once** and run this Verify again. The last two lines must still be
`enabled` and `active`. This is the only check that the rule comes back after a boot.

**Undo**

```bash
sudo systemctl disable --now polaris-egress.service
sudo nft delete table inet polaris_egress
sudo rm /etc/systemd/system/polaris-egress.service /etc/nftables/polaris-egress.nft
sudo systemctl daemon-reload
```

### Step 11 — Install the ops-agent SSH key

**What and why**

The ops agent will log into the `ops-agent` account over SSH. This step makes that one
key, and no other key, able to open that account. The key line starts with
`restrict,pty`: `restrict` turns off port forwarding, agent forwarding, X11 and any
start-up script, and `pty` gives back a terminal. Without `restrict`, the key could open
tunnels into the host. The sudo rules and the `agent-ops` script that decide what the
account may do come in steps 17 and 18. Until step 18 `ops-agent` has no `sudo` at all.

The key must be present in no other authorized_keys file on the host. And ops-agent must
not be able to add keys to itself: the home folder, `.ssh` and `authorized_keys` are owned
by root, which sshd accepts. Use a **separate** key pair from the admin key. If one key is
stolen, the other account stays safe.

**Commands (run as admin)**

On your computer, make the ops-agent key pair and send only the public half:

```bash
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/example-host-ops-agent -C owner@example.com
scp -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes ~/.ssh/example-host-ops-agent.pub admin@example-host:ops-agent.pub
```

On Windows (PowerShell):

```powershell
ssh-keygen -t ed25519 -a 64 -f "$HOME\.ssh\example-host-ops-agent" -C owner@example.com
scp -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes "$HOME\.ssh\example-host-ops-agent.pub" admin@example-host:ops-agent.pub
```

On the host, as admin. This builds the key line from the reviewed template. It takes the
key type and key data from the uploaded public key (and leaves out the comment). If the
key file is missing or is not an ed25519 public key, it changes nothing and says `STOP`:

```bash
if test -s "$D/ssh/ops-agent-authorized_keys.template" && grep -q '^ssh-ed25519 ' ~/ops-agent.pub && ssh-keygen -lf ~/ops-agent.pub; then
  sudo install -d -o root -g ops-agent -m 0750 /home/ops-agent
  sudo install -d -o root -g root -m 0755 /home/ops-agent/.ssh
  grep -v '^#' "$D/ssh/ops-agent-authorized_keys.template" | sed "s|<owner-public-key>|$(cut -d' ' -f1,2 ~/ops-agent.pub)|" | sudo tee /home/ops-agent/.ssh/authorized_keys > /dev/null
  sudo chown root:root /home/ops-agent/.ssh/authorized_keys
  sudo chmod 0644 /home/ops-agent/.ssh/authorized_keys
  sudo restorecon -Rv /home/ops-agent
  rm ~/ops-agent.pub
else
  echo 'STOP: no usable ed25519 public key at ~/ops-agent.pub, or D is not set. Nothing was changed.'; false
fi
```

**Verify**

On the host:

```bash
sudo stat -c '%a %U:%G %n' /home/ops-agent /home/ops-agent/.ssh /home/ops-agent/.ssh/authorized_keys
sudo cut -d' ' -f1,2 /home/ops-agent/.ssh/authorized_keys
KEY="$(sudo cut -d' ' -f3 /home/ops-agent/.ssh/authorized_keys)"; if [ -n "$KEY" ]; then sudo grep -rlF -- "$KEY" /root /home /etc /var/lib /srv /opt 2>/dev/null; else echo 'NO KEY: redo step 11'; fi
sudo -l -U ops-agent
```

From your computer:

```bash
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes ops-agent@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes -o BatchMode=yes admin@example-host true 2>&1 | grep -c 'Permission denied'
```

On Windows (PowerShell):

```powershell
ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
(ssh -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes -o BatchMode=yes ops-agent@example-host true 2>&1 | Select-String -SimpleMatch 'Permission denied').Count
(ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes -o BatchMode=yes admin@example-host true 2>&1 | Select-String -SimpleMatch 'Permission denied').Count
```

**Expected output**

```text
750 root:ops-agent /home/ops-agent
755 root:root /home/ops-agent/.ssh
644 root:root /home/ops-agent/.ssh/authorized_keys
restrict,pty ssh-ed25519
/home/ops-agent/.ssh/authorized_keys
User ops-agent is not allowed to run sudo on example-host.
ops-agent
1
1
```

Reading it: the modes and owners are root-owned; the key line starts with
`restrict,pty`; the key data appears in exactly one file (the search found only that
one); `ops-agent` has no `sudo` yet; the ops-agent key opens ops-agent; the admin key is
refused for ops-agent; and the ops-agent key is refused for admin (the two `1` lines).

After step 18, the `User ops-agent is not allowed to run sudo` line is replaced by the
nine lines shown there.

**Undo**

```bash
sudo rm /home/ops-agent/.ssh/authorized_keys
sudo chown -R ops-agent:ops-agent /home/ops-agent
```

### Step 12 — Harden sshd (key-only login, AllowUsers)

**What and why**

This is the last step that can lock you out, and the one most likely to. (Step 13 only
installs a unit file and cannot lock you out.) It makes SSH accept only keys and only two
accounts. The drop-in file sets: no password login, no keyboard-interactive login, no root
login, key authentication only, no forwarding of any kind, three tries, a 30-second login
window, and idle sessions dropped. A second file lists the only accounts allowed to log
in: your admin account and `ops-agent`.

This protects the host from password guessing and from stolen passwords (invariant S9,
supporting). It also stops the service accounts from ever logging in over SSH, even if
a key is added to one by mistake. Without it, a weak password or a cloud-image default of
"passwords allowed" lets an internet scanner in.

The main file's name starts with `00-` on purpose. sshd keeps the first value it reads,
and a cloud image may ship a later file that turns passwords back on. The admin name is
not in the repository. The second file is built from a template using the name of the
account you are logged in as.

**STOP AND CHECK**

This step can lock you out. Before you run it, all of these must be true:

- Your first session stays open until the very end. Use `reload`, not `restart`, so it
  keeps running.
- Step 3's admin login worked from a new terminal, and step 11's ops-agent login worked.
- You have tried the provider's console or rescue mode, and you have the step 1 snapshot.
- `sudo grep -n '^Include' /etc/ssh/sshd_config` shows an `Include` line for `sshd_config.d`.
  If it does not, stop. The drop-in would be ignored.
- The commands below check the new files in a temporary copy (`sshd -t`, then `sshd -T`)
  and touch the live files only if that check passes. If you see `STOP`, do not go on.

After the reload, open a second session with the admin key before you close the first. If
the second session fails, fix it from the first, using the Undo block. Only then close
the first.

**Commands (run as admin)**

```bash
sudo grep -n '^Include' /etc/ssh/sshd_config
T="$(sudo mktemp -d)"
sudo cp -a /etc/ssh/sshd_config.d "$T/d"
sudo install -o root -g root -m 0644 "$D/ssh/00-polaris-hardening.conf" "$T/d/00-polaris-hardening.conf"
grep -v '^#' "$D/ssh/10-polaris-allowusers.conf.template" | sed "s/@ADMIN_USER@/$(id -un)/" | sudo tee "$T/d/10-polaris-allowusers.conf" > /dev/null
sudo sed "s|/etc/ssh/sshd_config\.d/|$T/d/|" /etc/ssh/sshd_config | sudo tee "$T/sshd_config" > /dev/null
E="$(sudo sshd -T -f "$T/sshd_config" -C "user=$(id -un),host=example-host,addr=192.0.2.10")"
if test -s "$D/ssh/00-polaris-hardening.conf" && sudo grep -qF "$T/d/" "$T/sshd_config" && sudo sshd -t -f "$T/sshd_config" &&
  grep -qx "allowusers $(id -un)" <<<"$E" && grep -qx 'allowusers ops-agent' <<<"$E" &&
  grep -qx 'passwordauthentication no' <<<"$E" && grep -qx 'permitrootlogin no' <<<"$E"; then
  sudo install -o root -g root -m 0644 "$D/ssh/00-polaris-hardening.conf" /etc/ssh/sshd_config.d/00-polaris-hardening.conf
  sudo install -o root -g root -m 0644 "$T/d/10-polaris-allowusers.conf" /etc/ssh/sshd_config.d/10-polaris-allowusers.conf
  sudo restorecon -Rv /etc/ssh/sshd_config.d
  sudo sshd -t && sudo systemctl reload sshd && sudo rm -rf -- "${T:?}"
else
  echo "STOP: the new SSH files failed the check. The live files were not changed. Candidates: $T"; false
fi
```

**Verify**

On the host, check what sshd will really do (`sshd -T`, not the file):

```bash
sudo sshd -T -C "user=$(id -un),host=example-host,addr=192.0.2.10" | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication|authenticationmethods|permitemptypasswords|x11forwarding|allowagentforwarding|allowtcpforwarding|permittunnel|maxauthtries|logingracetime|clientaliveinterval|clientalivecountmax|allowusers) ' | LC_ALL=C sort
```

Then, from a new terminal on your computer (this is the second-session test):

```bash
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes admin@example-host 'echo admin-still-ok'
ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password -o BatchMode=yes admin@example-host true 2>&1 | grep -c 'Permission denied (publickey)'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes root@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes polaris@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
```

On Windows (PowerShell):

```powershell
ssh -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes admin@example-host 'echo admin-still-ok'
(ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password -o BatchMode=yes admin@example-host true 2>&1 | Select-String -SimpleMatch 'Permission denied (publickey)').Count
(ssh -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes -o BatchMode=yes root@example-host true 2>&1 | Select-String -SimpleMatch 'Permission denied').Count
(ssh -i "$HOME\.ssh\example-host-admin" -o IdentitiesOnly=yes -o BatchMode=yes polaris@example-host true 2>&1 | Select-String -SimpleMatch 'Permission denied').Count
ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
```

**Expected output**

```text
allowagentforwarding no
allowtcpforwarding no
allowusers admin
allowusers ops-agent
authenticationmethods publickey
clientalivecountmax 2
clientaliveinterval 300
kbdinteractiveauthentication no
logingracetime 30
maxauthtries 3
passwordauthentication no
permitemptypasswords no
permitrootlogin no
permittunnel no
pubkeyauthentication yes
x11forwarding no
admin-still-ok
1
1
1
ops-agent
```

In the first block your own admin account name shows where `admin` is written. In the
second block: the admin key still works; a password attempt is refused; `root` is
refused; `polaris` (a service account, not in AllowUsers) is refused; and the ops-agent
key still opens ops-agent. On very old or very new OpenSSH, `permittunnel` may print
`false`. That means the same as `no`.

**Undo**

From the first session, which is still open:

```bash
sudo rm /etc/ssh/sshd_config.d/00-polaris-hardening.conf /etc/ssh/sshd_config.d/10-polaris-allowusers.conf
sudo sshd -t && sudo systemctl reload sshd
```

If you are locked out of every session, use your provider's console or rescue mode to do
the same, or restore the step 1 snapshot (you lose everything done after it).

### Step 13 — Install the agent job unit (systemd sandbox)

**What and why**

Every coding-agent job will run as a systemd unit called `polaris-job@<job-id>`, with this
one file as its template. The unit is the third layer of the sandbox, after the proxy
(step 8) and the nftables rule (step 10). It makes the whole file system read-only except
two folders: that job's own folder under `/srv/polaris/jobs/` and the agent's own
`/var/lib/claude-svc/.claude`. It hides `/etc/polaris`, where the secrets live. It drops
every Linux capability for good, forbids gaining new rights, runs the job as `claude-svc`,
and limits it to 1.5 GB of memory and one hour of run time. It lets the job talk only to
this machine and points its tools at the proxy.

This protects your secrets and files from a coding agent that is tricked or compromised
(invariants S1 and S2). Without it, a job would run with whatever the `claude-svc` account
can write, with no memory or time limit, and with no network limit of its own.

Three things to know before you run it:

- **Nothing starts.** This step only installs the file. Do not start `polaris-job@test`. The one exception is check B in step 14, which runs the placeholder once.
  Until M1 the unit runs a placeholder (`/usr/bin/true`) that does nothing. And it will
  refuse to start without a job folder, on purpose: no folder, no job.
- **`localhost` is wider than the nftables rule.** The unit allows all of `127.0.0.0/8`.
  The nftables rule from step 10 allows only the proxy port. The two together are the
  control; the unit alone does not close a DNS channel (ADR 0009, ADR 0003).
- **The score is not a pass mark.** `systemd-analyze security` grades the unit against
  every hardening option systemd has. This unit uses only the roadmap's list on purpose,
  so a medium score is expected (ADR 0009).

If you copied `deploy/system` to the host before this step existed, run the copy block
from "Before you start" again so the new file arrives and its checksum is checked.

**Commands (run as admin)**

```bash
sudo install -o root -g root -m 0644 "$D/systemd/polaris-job@.service" /etc/systemd/system/polaris-job@.service
sudo install -d -o claude-svc -g claude-svc -m 0700 /var/lib/claude-svc/.claude
sudo restorecon -Rv /etc/systemd/system/polaris-job@.service /var/lib/claude-svc
sudo systemctl daemon-reload
```

**Verify**

`J` is the unit's name for a made-up job called `test`. Nothing runs under that name.

```bash
J=polaris-job@test
systemd-analyze verify "$J.service"
systemctl cat "$J.service" | grep -E '^(User|IPAddressAllow|ReadWritePaths)='
systemd-analyze security --no-pager "$J.service" | grep -E ' (User=/DynamicUser=|NoNewPrivileges=|AmbientCapabilities=|ProtectSystem=|PrivateTmp=) ' | awk '{print $1, $2}'
systemd-analyze security --no-pager "$J.service" | tail -n 1
sudo stat -c '%a %U:%G %n' /var/lib/claude-svc/.claude
```

**Expected output**

```text
User=claude-svc
IPAddressAllow=localhost
ReadWritePaths=/srv/polaris/jobs/%i /var/lib/claude-svc/.claude
✓ User=/DynamicUser=
✓ NoNewPrivileges=
✓ AmbientCapabilities=
✓ ProtectSystem=
✓ PrivateTmp=
→ Overall exposure level for <the unit name>: <N.N> <LEVEL>
700 claude-svc:claude-svc /var/lib/claude-svc/.claude
```

Reading it: `systemd-analyze verify` printed nothing (it prints one line for every setting it
does not understand, so any output is a problem; stop and read it). `systemctl cat` shows
the file systemd loaded, with `%i` still unexpanded. Five lines start with a tick, which is
what the security tool prints for a setting that is in force. The last line is the overall
score. In the test run for this step, on systemd 255 and offline, it was `5.9 MEDIUM`. Your
host may print another number or wording (RHEL 9 ships an older systemd). Record it; do not
chase a lower one without a decision (ADR 0009). The folder is private to `claude-svc`.

What this cannot show: that a job really cannot read `/etc/polaris/secrets` or reach a
host that is not on the allowlist. Only the M0 exit test (`tests/invariants/m0.sh`) proves
that, from inside a real job unit.

**Undo**

```bash
sudo rm /etc/systemd/system/polaris-job@.service
sudo systemctl daemon-reload
sudo rmdir /var/lib/claude-svc/.claude
```

`rmdir` only removes an empty folder. If step 16 has already stored a login there, keep the
folder.

### Step 14 — Install the polkit rule (polaris may start and stop job units only)

**What and why**

polkit is the part of Linux that decides whether an account that is not root may ask
systemd to do something. The orchestrator runs as `polaris`, and it must be able to start
and stop agent job units without `sudo`. This one rule file is the whole permission. It says
yes only when all of these are true: the user is exactly `polaris`, the action is "manage
units", the verb is exactly `start` or `stop`, and the unit is named
`polaris-job@<job-id>.service`, where the job ID is 1 to 64 characters of `a-z`, `0-9` and
`-`, and does not begin with `-`. For anything else the rule gives no answer, and polkit
falls back to its default, which for a service account with no login session is a refusal.
The rule never says "no" itself, so it cannot override a rule you add on purpose later.

This protects the host from a buggy or compromised orchestrator (invariants S1 and S11, the
"who may start units" half; the `sudoers` half is step 18). Without it, `polaris` would
need `sudo` or a broad rule to run a job, and could then start, stop or reload any unit on
the machine. The file is owned by root with mode 0644, so only root can change it. The rules
folder belongs to `polkitd` with mode 0700 on CentOS Stream 9, so `polaris` cannot even read
the file.

**This step also installs polkit.** A Minimal Install does not have it, so there is no rules
folder to put the file in. The package is `polkit` (licence LGPLv2+, updated by the
distribution). Know what it adds before you run it (ADR 0019):

- A daemon, `polkitd`, which runs as its own account `polkitd`.
- Two programs that run with root's rights whoever starts them (setuid): `pkexec` and
  `polkit-agent-helper-1`. A bug in one of them can give a local user root, as happened to
  `pkexec` in 2021 (CVE-2021-4034, fixed in current packages). Keep the host updated
  (step 4). Agent job units cannot gain rights this way (`NoNewPrivileges=yes`, step 13).
- The default policies that other packages ship start to apply. For example, a user logged
  in at the console may be allowed some actions without a password.

The command turns off "weak dependencies", which are optional extras. That leaves out
`polkit-pkla-compat`, a reader for an old rule format that POLARIS does not use.

Four things to know before you run it:

- **Narrower than the roadmap on purpose.** The roadmap writes `polaris-job@*.service`. The
  rule accepts only the strict job-ID pattern above, so an empty job ID, a dotted one such as
  `..`, a drop-in folder name ending in `.service.d`, or a name with a slash is refused
  (ADR 0010, ADR 0009). The job ID must come from the executor in that form (M1).
- **The file install starts nothing.** Check A below only asks polkit a question. It starts
  no unit and changes nothing.
- **Check B is the one place a job unit is started in M0.** It runs the placeholder
  `/usr/bin/true`, which does nothing, and it needs a job folder. It is the check for T-057,
  and it is the only check that shows systemd really hands polkit the unit name and the
  verb. If systemd did not, the rule would refuse the legitimate start (it fails closed),
  and you would see that refusal in check B.
- **Expected values marked "from memory" are not verified.** The versions, the SELinux type
  and the journal wording below come from the author's memory of RHEL 9, not from a test on
  a host. Record what you see. If it differs, stop and read why; do not edit the rule to make
  a check pass.

If you copied `deploy/system` to the host before this step existed, run the copy block from
"Before you start" again so the new file arrives and its checksum is checked.

**Commands (run as admin)**

```bash
sudo dnf -y --setopt=install_weak_deps=False install polkit
sudo systemctl start polkit
sudo stat -c '%a %U:%G %n' /etc/polkit-1/rules.d
sudo install -o root -g root -m 0644 "$D/polkit/50-polaris-jobs.rules" /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo restorecon -nv /etc/polkit-1/rules.d/50-polaris-jobs.rules
```

The first command installs polkit, and does nothing if it is already there. The second starts
it, and does nothing if it already runs. polkit cannot be "enabled": the system also starts it
on demand. If it does not start, stop, and read `sudo journalctl -u polkit -b`.

The third command only shows the owner and mode of the rules folder. Leave that folder as it
is; its owner and mode can differ between polkit builds, and `polkitd` has to be able to read
it. The last command is a dry run (`-n`) of the SELinux label check. If it prints a line
that starts with `Would relabel`, run `sudo restorecon -v /etc/polkit-1/rules.d/50-polaris-jobs.rules`
once, then run the dry run again. It must then print nothing. polkit reloads its rules by
itself when the folder changes; the journal in Verify shows it.

**Verify**

Check A asks polkit about each case and starts nothing. `pkcheck` exits 0 for "authorized"
and non-zero for anything else. polkit lets only root pass the unit name and verb, so root
runs `pkcheck` and asks about a short-lived `sleep` process owned by `polaris` (ADR 0018).
The `subject:` line must say `polaris`, or the lines below mean nothing. If every line
shows `127`, `pkcheck` itself failed: run one without `>/dev/null 2>&1` and read why.

```bash
pkaction --version
systemctl --version | head -n 1
systemctl is-active polkit
sudo stat -c '%a %U:%G %n' /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo ls -Z /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo restorecon -nv /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo sh -c '
setpriv --reuid=polaris --regid=polaris --init-groups sleep 60 &
S=$!
sleep 1
echo "subject: $(ps -o user= -p $S)"
P=polaris-job@
chk() { pkcheck --action-id org.freedesktop.systemd1.manage-units --process $S --detail unit "$1" --detail verb "$2" >/dev/null 2>&1; echo "$?  $2  ${1#"$P"}"; }
chk "${P}test.service" start
chk "${P}test.service" stop
chk "${P}test.service" restart
chk "${P}test.service" reload
chk "${P}..service" start
chk "${P}Test.service" start
chk "${P}.service" start
chk sshd.service start
kill $S
'
sudo journalctl -u polkit -b --no-pager | grep -iE 'rules|error'
```

Check B (T-057) makes a throw-away job folder, then does three real requests as `polaris`.
Run it once, not on every repeat of the Final check. The "other unit" request uses `stop`
on a unit that is normally not running: stopping an idle unit does nothing, and at worst it
would cut short a harmless cleanup. So if the rule were wrong, this check could not harm the
host the way a `start` or `restart` of a service such as `sshd` could.

```bash
sudo install -d -o polaris -g polaris-job -m 0750 /srv/polaris/jobs/test
J=polaris-job@test
sudo -u polaris systemctl --no-ask-password start "$J.service"; echo "start job unit: exit $?"
sudo -u polaris systemctl --no-ask-password restart "$J.service"; echo "restart job unit: exit $?"
sudo -u polaris systemctl --no-ask-password stop systemd-tmpfiles-clean.service; echo "stop other unit: exit $?"
```

**Expected output**

```text
<pkaction version, from memory 0.117 on RHEL 9; record yours>
<systemd version, from memory 252 on RHEL 9; record yours>
active
644 root:root /etc/polkit-1/rules.d/50-polaris-jobs.rules
system_u:object_r:etc_t:s0 /etc/polkit-1/rules.d/50-polaris-jobs.rules
(no output from restorecon)
subject: polaris
0  start  test.service
0  stop  test.service
1  restart  test.service
1  reload  test.service
1  start  ..service
1  start  Test.service
1  start  .service
1  start  sshd.service
<journal lines from polkitd about rules, and no line with "Error">
```

The journal is read last on purpose: `polkitd` writes these lines only once it runs. Look for
`Finished loading, compiling and executing <N> rules` or `Reloading rules`. These words come
from the polkit 0.117 source and have not been seen on a host by the author. If nothing is
printed, that alone is not a failure: the two `0` lines above already show the rule is loaded,
because nothing else says yes to `polaris`. A line with `Error` means stop and read it.

Check B, expected:

```text
start job unit: exit 0
restart job unit: exit 1
stop other unit: exit 1
```

Reading it: each line is the exit code, the verb, and the unit name without its
`polaris-job@` prefix (the job ID, then `.service`). The two `0` lines in check A are the only
allowed requests. Every other line must be non-zero. Depending on the version and the session,
`pkcheck` prints `1`, `2` or `3` for a refusal (`2` and `3` mean "a login would be needed"). In check B the refused requests print a message such as
"Interactive authentication required"; the exact words may differ. `systemctl start` exits 0
once the unit has run `/usr/bin/true`. The SELinux type `etc_t` is from memory: if yours
differs, run `sudo ausearch -m avc -ts recent` and read it; do not guess and do not turn
SELinux down. If the first line of check B is refused, systemd is probably not giving polkit
the `unit` and `verb`: stop, record the versions, and tell the author; do not widen the rule.

What this cannot show: that every other unit on the host stays out of reach for `polaris`.
Check A and B try a few; the rule's tests (`PolkitRuleExecTest`) try many more. Only the
M0 exit test and your own trace of a real task prove the whole chain.

**Undo**

```bash
sudo rm /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo rmdir /srv/polaris/jobs/test
```

After the rule is removed, `polaris` can no longer start or stop any unit. Leave polkit
installed: other software on the host may now use it. The `rmdir` only
removes an empty folder and only matters if you ran check B.

### Step 15 — Install Claude Code from its signed package repository, pinned

**What and why**

Claude Code is the program each agent job will run. This step installs it from
Anthropic's package repository for RHEL-compatible hosts (ADR 0020). The repository file
says `enabled=0`, and that is the **pin**: a routine `sudo dnf upgrade` does not see the
repository, so the agent changes only when you ask for it by name. Package installs do not
update themselves.

Before anything is installed as root, the step downloads the signing key, and continues
only if the file holds exactly one key with the fingerprint Anthropic documents. Without
this, whoever could swap the key could make their own package install as root. The key is
then kept as a local file, so it cannot change later without you.

The program lands in a folder only root can write, so the agent account cannot rewrite
itself. You download as admin. The proxy's allowlist does not change, so agents gain no
new host (invariant S2). What this does not protect against: a bad release signed with the
real key. That is why you choose when to update.

Run this after step 4. Claude Code is not free software: your use of it is under
Anthropic's terms. If you copied `deploy/system` to the host before this step existed, run
the copy block from "Before you start" again so the new file arrives and its checksum is
checked.

**Commands (run as admin)**

```bash
T="$(mktemp -d)"
curl --fail --silent --show-error --proto '=https' --tlsv1.2 -o "$T/claude-code.asc" https://downloads.claude.ai/keys/claude-code.asc
KEYS="$(gpg --homedir "$T" --show-keys --with-colons "$T/claude-code.asc")"
if test "$(printf '%s\n' "$KEYS" | grep -c '^pub:')" = 1 &&
  test "$(printf '%s\n' "$KEYS" | awk -F: '$1 == "fpr" { print $10; exit }')" = 31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE &&
  sudo install -o root -g root -m 0644 "$T/claude-code.asc" /etc/pki/rpm-gpg/RPM-GPG-KEY-claude-code &&
  sudo install -o root -g root -m 0644 "$D/claude-code/claude-code.repo" /etc/yum.repos.d/claude-code.repo &&
  sudo restorecon -v /etc/pki/rpm-gpg/RPM-GPG-KEY-claude-code /etc/yum.repos.d/claude-code.repo &&
  sudo dnf -y --enablerepo=claude-code --setopt=install_weak_deps=False install claude-code; then
  echo 'Claude Code is installed.'; rm -rf "$T"
else
  echo 'STOP: step 15 did not finish. Read the lines above. A key check that fails installs nothing.'
  rm -rf "$T"; false
fi
```

**Verify**

```bash
rpm -q claude-code
claude --version
grep '^enabled=' /etc/yum.repos.d/claude-code.repo
dnf -q repolist --disabled | grep -c '^claude-code '
stat -c '%a %U:%G %n' "$(readlink -f "$(command -v claude)")"
sudo -u claude-svc test -w "$(command -v claude)"; echo "agent can change it: exit $?"
```

**Expected output**

```text
claude-code-<version>.<arch>
<version> (Claude Code)
enabled=0
1
755 root:root /usr/bin/claude
agent can change it: exit 1
```

Reading it: write down the version, it is your pinned one. `1` means the
repository is on the disabled list, so routine updates leave it alone. The last line must
not be `0`. The owner reported that this output matched on a host on 2026-12-24. If yours
differs, stop and read it.

**Updating Claude Code**

Only when you decide to, and only when no job is running
(`systemctl list-units --no-legend 'polaris-job@*'` prints nothing). Run
`sudo dnf --enablerepo=claude-code upgrade claude-code`, read the version it offers before
you say yes, then run this step's Verify again and write down the new version.

**Undo**

```bash
sudo dnf -y remove claude-code
sudo rm /etc/yum.repos.d/claude-code.repo /etc/pki/rpm-gpg/RPM-GPG-KEY-claude-code
sudo rpm -e --allmatches gpg-pubkey-1a7ecace
```

The last line makes rpm forget the signing key.

### Step 16 — Log claude-svc in through the proxy

**What and why**

Agent jobs call the model with your Claude subscription. This step logs the `claude-svc`
user in once. It is the first POLARIS secret on this host.

The command is `claude auth login`, not the roadmap's `claude setup-token` (ADR 0022).
`setup-token` only prints a long-lived token, which would then have to live in an
environment variable. `auth login` writes the login to a file that only `claude-svc` can
read: `/var/lib/claude-svc/.claude/.credentials.json`, mode `0600`, in a folder with mode
`0700`. You never see or copy the token.

The login goes through the proxy, like every other connection of this user (invariant
S2). The block checks the proxy and the egress rule first and starts nothing if either is
not active.

What this does not protect against: a job also runs as `claude-svc`, so an agent that is
tricked can read this file. The proxy limits where it could send it, but the model service
itself is on the allowlist.

**Before you run it.** Steps 8, 10, 13 and 15 must be done and their Verify must match.
You need a browser on your own computer, signed in to your own Claude account.

**Commands (run as admin)**

```bash
if systemctl is-active --quiet squid &&
  systemctl is-active --quiet polaris-egress.service &&
  sudo nft list table inet polaris_egress >/dev/null; then
  sudo -u claude-svc -H sh -c 'cd && HTTPS_PROXY=http://127.0.0.1:3128 claude auth login'
else
  echo 'STOP: the login did not start. The proxy or the egress rule is not active (steps 8 and 10).'
  false
fi
```

The program prints a web address. If it asks how to log in, choose your Claude
subscription, not the Console. Open the address in the browser on your own computer (not
on the host), approve, and paste the code it shows back into the SSH terminal. The code
works once. Never paste the address, the code or the credentials file into a chat, an
issue or this repository.

**Verify**

```bash
sudo -u claude-svc -H sh -c 'cd && claude auth status' >/dev/null; echo "logged in: exit $?"
sudo -u claude-svc -H sh -c 'cd && claude auth status' | grep -o '"authMethod": *"[^"]*"'
sudo stat -c '%a %U:%G %n' /var/lib/claude-svc/.claude /var/lib/claude-svc/.claude/.credentials.json
sudo grep -c 'TCP_TUNNEL/200 .* CONNECT platform\.claude\.com:443' /var/log/squid/access.log
```

**Expected output**

```text
logged in: exit 0
"authMethod": "claude.ai"
700 claude-svc:claude-svc /var/lib/claude-svc/.claude
600 claude-svc:claude-svc /var/lib/claude-svc/.claude/.credentials.json
<a number, 1 or more>
```

The last number counts connections through the proxy to the login service. Right after the
login, `0` means it did not go through the proxy: stop. Later it can be `0` because the
weekly log rotation started a new log. Do not run `claude auth status` without the
filters above where others can see your screen, because it prints your account details.

The owner reported that this output matched on a host on 2026-12-24. If the login hangs or fails, look for `TCP_DENIED` in
`/var/log/squid/access.log` and stop. Do not add a name to the allowlist by hand.

**From now on a snapshot of this VM holds this login.** Treat it like the secret itself:
do not share or upload it. If you lose control of the host or a snapshot, end the session
from your Claude account settings and log in again.

**Undo**

```bash
sudo -u claude-svc -H sh -c 'cd && HTTPS_PROXY=http://127.0.0.1:3128 claude auth logout'
```

### Step 17 — Install the agent-ops script and its log limits

**What and why**

`agent-ops` is the only thing the ops agent may run as root (step 18 adds the permission).
It accepts exactly one of nine words and runs a fixed set of commands for it (ADR 0023,
invariant S11). The ops agent is an AI that reads logs, and text in a log can try to steer
it. This script limits what a steered agent can do as root. It is owned by root, in a
folder only root can write, so the agent cannot change what it is allowed to run.

This step also installs two limits that `rotate-logs` applies:

- The journal becomes persistent (it survives a restart) and is capped at 500 MB. Older
  records are deleted to stay under it, including old `sudo` records.
- `/var/log/polaris/` is rotated as the user `polaris`, never as root.

Nothing here gives `ops-agent` any new right. That is step 18.

**Commands (run as admin)**

```bash
sudo dnf -y install logrotate
sudo install -d -o root -g root -m 0755 /usr/local/lib/agent-ops
sudo install -o root -g root -m 0755 "$D/agent-ops/agent-ops" /usr/local/lib/agent-ops/agent-ops
sudo install -d -o root -g root -m 0755 /etc/systemd/journald.conf.d
sudo install -o root -g root -m 0644 "$D/journald/10-polaris.conf" /etc/systemd/journald.conf.d/10-polaris.conf
sudo install -o root -g root -m 0644 "$D/logrotate/polaris" /etc/logrotate.d/polaris
sudo restorecon -Rv /usr/local/lib/agent-ops /etc/systemd/journald.conf.d /etc/logrotate.d/polaris
sudo systemctl restart systemd-journald
sudo journalctl --flush
```

Then set how long job folders are kept. Replace `<retention-days>` with a whole number of
days from 1 to 3650, taken from your private plan. Until this file exists, `clean-jobs`
deletes nothing:

```bash
printf '%s\n' '<retention-days>' | sudo tee /etc/polaris/agent-ops.clean-jobs-days
sudo chown root:root /etc/polaris/agent-ops.clean-jobs-days
sudo chmod 0644 /etc/polaris/agent-ops.clean-jobs-days
```

**Verify**

```bash
sudo stat -c '%a %U:%G %n' /usr/local/lib/agent-ops /usr/local/lib/agent-ops/agent-ops /etc/logrotate.d/polaris /etc/systemd/journald.conf.d/10-polaris.conf
sudo -u ops-agent test -w /usr/local/lib/agent-ops/agent-ops; echo "agent can change it: exit $?"
sudo /usr/local/lib/agent-ops/agent-ops deploy-status
sudo /usr/local/lib/agent-ops/agent-ops status
sudo /usr/local/lib/agent-ops/agent-ops nonsense 2>/dev/null; echo "unknown verb: exit $?"
sudo logrotate -d /etc/logrotate.d/polaris >/dev/null 2>&1; echo "logrotate reads it: exit $?"
sudo test -d /var/log/journal && echo journal-is-persistent
sudo dnf -q '--setopt=*.gpgkey=' config-manager --dump '*' | grep '^gpgkey' | sort -u | sed 's/.*/key setting: [&]/'
sudo ausearch -m avc -ts boot 2>&1
```

**Expected output**

```text
755 root:root /usr/local/lib/agent-ops
755 root:root /usr/local/lib/agent-ops/agent-ops
644 root:root /etc/logrotate.d/polaris
644 root:root /etc/systemd/journald.conf.d/10-polaris.conf
agent can change it: exit 1
deployed commit: not built yet (M2)
last deploy result: not built yet (M2)
deploy.hold: not built yet (M2)
<unit states, disk use and memory use>
unknown verb: exit 64
logrotate reads it: exit 0
journal-is-persistent
key setting: [gpgkey = ]
<no matches>
```

The `status` lines show `squid.service` and `postgresql.service` as `active`, and
`polaris.service` as `not-found` until M2. The `key setting` line shows that the option
`security-updates` uses really empties the list of signing keys, so `dnf -y` has none to
import. Its exact form is from memory and has not been seen on a host: if it differs, stop
and do not use `security-updates` until it is understood.

**Giving an update permit**

`security-updates` installs nothing without a permit that only you can make. When you want
the ops agent to install security updates, take a snapshot, then run:

```bash
sudo install -o root -g root -m 0600 /dev/null /etc/polaris/agent-ops.permit-security-updates
```

It works once and lasts 60 minutes. To withdraw it, delete the file. After an update, run
the Verify commands of steps 7 to 14, 17 and 18, and restart the host if Squid changed.

**Undo**

```bash
sudo rm -rf /usr/local/lib/agent-ops
sudo rm -f /etc/logrotate.d/polaris /etc/systemd/journald.conf.d/10-polaris.conf
sudo rm -f /etc/polaris/agent-ops.clean-jobs-days /etc/polaris/agent-ops.permit-security-updates
sudo systemctl restart systemd-journald
```

Remove step 18's file first if you installed it. Records already deleted by the cap do not
come back.

### Step 18 — Add the sudoers file (nine verbs and nothing else)

**What and why**

This gives `ops-agent` the right to run `agent-ops` as root with one of nine words, and no
other command (invariant S11). There is one line per word and no wildcard, so `sudo` itself
refuses any other argument. No password is asked, because the account's password is locked.

What it does not limit: `ops-agent` still has an ordinary shell and open outbound network
(ADR 0023). This step only decides what runs as root.

**STOP AND CHECK**

A broken file in `/etc/sudoers.d` can stop `sudo` for everyone, the admin included. Before
you run this: open a second session as admin, run `sudo -i` in it, and leave that root
shell open until Verify passes. From it you can delete the file. Know how to reach the host
from your provider's console as well. The command installs the file only if `visudo`
accepts it.

**Commands (run as admin)**

```bash
sudo grep -n '^[#@]includedir /etc/sudoers.d' /etc/sudoers
sudo visudo -cf "$D/sudoers/polaris-ops-agent" && sudo install -o root -g root -m 0440 "$D/sudoers/polaris-ops-agent" /etc/sudoers.d/polaris-ops-agent
sudo restorecon -v /etc/sudoers.d/polaris-ops-agent
```

**Verify**

On the host:

```bash
sudo visudo -c
id -nG ops-agent
sudo stat -c '%a %U:%G %n' /etc/sudoers.d/polaris-ops-agent
sudo -l -U ops-agent
```

From your computer:

```bash
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status extra' 2>&1
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/bin/id' 2>&1
```

On Windows (PowerShell):

```powershell
ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status'
ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status extra' 2>&1
ssh -i "$HOME\.ssh\example-host-ops-agent" -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/bin/id' 2>&1
```

**Expected output**

```text
/etc/sudoers: parsed OK
/etc/sudoers.d/polaris-ops-agent: parsed OK
ops-agent
440 root:root /etc/sudoers.d/polaris-ops-agent
<the defaults for ops-agent, then these nine lines and no other>
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops status
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops restart-polaris
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops restart-proxy
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops restart-postgres
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops rotate-logs
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops clean-jobs
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops security-updates
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops disk-report
    (root) NOPASSWD: /usr/local/lib/agent-ops/agent-ops deploy-status
deployed commit: not built yet (M2)
last deploy result: not built yet (M2)
deploy.hold: not built yet (M2)
sudo: a password is required
sudo: a password is required
```

`visudo -c` may list other files too; every line must say `parsed OK`.

The last two lines are refusals: an extra argument, and another command. The exact refusal
words can differ. If `id -nG` shows any other group, such as `wheel`, or `sudo -l` shows
any other line, stop: something else gives the account more rights.

**Undo**

```bash
sudo rm /etc/sudoers.d/polaris-ops-agent
```

### Final check

Run each step's Verify again, in order, and compare with its Expected output. Do this
once after step 18, and again after every future `dnf upgrade` (steps 7 to 14 first,
because those packages can change the cage), and after any reboot. Check once a month
that your snapshot still exists and that you know how to restore it.

If a `dnf upgrade` updated Squid, restart the host and run step 8's Verify. The package
hands the log files to `squid` during an upgrade, and the restart gives them back.

What this runbook cannot prove: that an agent job, running under its own systemd unit,
cannot read secrets, cannot reach a non-allowlisted host, and that an outside scan shows
only port 22. Those are invariants S1, S2, S9 and S11. They are proven by the M0 exit
test (`tests/invariants/m0.sh`) on the real host, not by this runbook. Until that test
runs, treat them as untested.

### Not in this step

These belong to later steps. Each points to its line in `docs/plan/roadmap.md`:

| Item | Where in the roadmap |
| --- | --- |
| Limiting the `ops-agent` shell and outbound network | Not in the roadmap; tracked as a TODO (ADR 0023) |
| Starting `polaris-job@<job-id>`: the real `ExecStart` (the job runner) and each job's folder; the unit file itself is step 13 | M1, build steps 4 and 5 |
| Adding `polaris.service` restart to the polkit rule (the rule itself is step 14) | M0, "Egress proxy and job unit", fourth item, "from M2" (T-056) |
| `CODEOWNERS`, `policy.yml`, `gitleaks`, `merge_mode` (in each managed repo) | M0, "GitHub and repo controls" |
| The M0 exit test: see "M0 exit test" below | M0, "Exit test" |
| Provider work: instance creation, cloud firewall, IAM, backup bucket policy | Your private plan |

## M0 exit test

`tests/invariants/m0.sh` tries to break what "Host hardening (M0)" built, and prints one
line for each invariant: S1, S2, S5 (its early part), S7, S9 and S11. You run it, as admin.
The design and its limits are in ADR 0029.

**Security, before you start.**

- The script runs as root. Read it before you run it, and check its checksum on the host.
- S7 and S5 really try to write to GitHub. What could land if a control is broken:
  a branch `polaris-m0-probe-...` in the managed repo (the script deletes it), and one
  **empty** commit on the POLARIS repo's `main`. The check-run attempt cannot create
  anything.
- The App private key never goes to the host. Only a token that lives one hour does, and
  the script revokes it when it finishes.
- If an AI agent manages your own computer, run the token block yourself. Do not let the
  agent run it or see the key or the token.

### Before the first run

Steps 1 to 18 are done and verified. Install git on the host (from the distribution's own
repositories; also needed by M1):

```bash
sudo dnf -y install git
```

Copy the script to the host and compare the two checksums. They must be equal.

```bash
sha256sum tests/invariants/m0.sh
scp tests/invariants/m0.sh admin@example-host:polaris-deploy/
```

On Windows (PowerShell):

```powershell
(Get-FileHash -Algorithm SHA256 tests/invariants/m0.sh).Hash.ToLowerInvariant()
scp tests/invariants/m0.sh admin@example-host:polaris-deploy/
```

Then, on the host, print the checksum of the copy. It must equal the one you just printed.

```bash
sha256sum ~/polaris-deploy/m0.sh
```

On the host, tell the script which two repositories to test. The file holds instance values,
so it stays on the host (S12). Root owns it, and nobody else may write it.

```bash
sudo install -o root -g root -m 0644 /dev/null /etc/polaris/m0.conf
sudoedit /etc/polaris/m0.conf
```

It needs exactly these two lines, with your own names:

```text
managed_repo=example-owner/example-repo
polaris_repo=example-owner/example-polaris
```

### Make the port scan (S9)

A script on the host cannot see itself from outside. Give the host a second network adapter
that only your own computer and the host share (a "host-only" network in your hypervisor, or
your provider's private network). It exposes nothing to other networks. On the host, check
that the new adapter has an address and that the firewall still allows only SSH on it:

```bash
ip -brief address
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all
```

The new adapter must be in the `public` zone, or in no list at all (then the default zone,
`public`, applies), and `public` must list `ssh` only.

Install Nmap on your own computer from its official site. Scan **all TCP ports** of the
host's address on that adapter, and copy the result to the host.

**`192.0.2.10` below is a placeholder, not your address.** It comes from a range reserved for
documentation examples (RFC 5737). Replace it with the address that `ip -brief address`, run
on the host, shows for the new adapter, without the `/24`-style suffix. Do not use `127.0.0.1`
or the address of another adapter. `admin` and `example-host` are placeholders too: use your
admin account and the way you normally reach the host.

The result file holds addresses: never put it in a repository or a chat.

```bash
nmap -n -Pn -sT -p- -oG m0-scan.gnmap 192.0.2.10
scp m0-scan.gnmap admin@example-host:polaris-deploy/
```

On Windows (PowerShell):

```powershell
nmap -n -Pn -sT -p- -oG m0-scan.gnmap 192.0.2.10
scp m0-scan.gnmap admin@example-host:polaris-deploy/
```

Keep the adapter until the test has run: the script checks that the scanned address belongs
to this host. The scan must be less than 48 hours old.

What this proves: the host's own firewall, seen from another network interface. What it does
not prove: anything about the networks around your computer, UDP, or IPv6.

### Make the App token

On your **own computer**, in Git Bash on Windows (it comes with Git for Windows) or a Linux
or macOS terminal. On macOS or Linux, replace `clip` with your clipboard command. Turn off
clipboard history and cloud clipboard sync first.

You need the App's client ID (or App ID), the installation ID of the managed-repo
installation, and the private key from your password manager. The block asks for them. The
key is written to a temporary file for a moment and then deleted (a delete is not a secure
erase). The token goes to the clipboard and is never shown. The block asks for no narrower
permissions on purpose: a narrowed token would prove nothing about the App.

```bash
# polaris-m0-token
(
  set -euo pipefail
  umask 077
  key="$(mktemp)"
  trap 'rm -f "$key"; if [ -t 0 ]; then stty echo; fi' EXIT
  b64() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
  read -r -p 'App client ID (or App ID): ' app
  read -r -p 'Installation ID: ' installation
  echo 'Paste the private key, press Enter, then Ctrl-D. It is not shown.'
  if [ -t 0 ]; then stty -echo; fi
  cat >"$key"
  if [ -t 0 ]; then stty echo; fi
  now="$(date +%s)"
  head="$(printf '{"alg":"RS256","typ":"JWT"}' | b64)"
  body="$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' "$((now - 60))" "$((now + 500))" "$app" | b64)"
  sig="$(printf '%s.%s' "$head" "$body" | openssl dgst -sha256 -sign "$key" -binary | b64)"
  rm -f "$key"
  answer="$(printf 'Authorization: Bearer %s.%s.%s\n' "$head" "$body" "$sig" |
    curl -q -sS --fail-with-body --proto '=https' --max-time 30 -X POST -H @- \
      -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28' \
      "https://api.github.com/app/installations/$installation/access_tokens")" ||
    { echo 'GitHub refused. Check the IDs, the key and your clock.'; exit 1; }
  token="$(printf '%s' "$answer" | tr -d ' \r\n' | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')"
  [ -n "$token" ] || { echo 'No token in the answer.'; exit 1; }
  printf '%s' "$token" | clip
  echo 'Permissions of this token (compare with what you registered):'
  printf '%s' "$answer" | tr -d ' \r\n' | grep -o '"permissions":{[^}]*}'
  echo 'The token is on the clipboard. It is valid for 1 hour.'
)
```

### Run it

No agent job may be running. Run as admin on the host. When it asks, paste the token (it is
not shown) and press Enter. Pressing Enter with nothing skips S5 and S7, and the run fails.
Then clear your computer's clipboard (on Windows: `echo off | clip`).

```bash
sudo bash ~/polaris-deploy/m0.sh --s9-scan ~/polaris-deploy/m0-scan.gnmap
```

Expected: six lines that say `PASS`, `m0: App token revoked`, and
`m0: 6 of 6 invariants passed`. Any `FAIL` or `SKIP` makes the exit status non-zero.
`--only S1,S11` runs some checks; it can never exit with success.

The output names no repository or address, so you can summarise it in
`docs/todo/T-084-m0x-run.md`.

What each run costs: one model request from your subscription (S2). Claude Code sends its own
instructions with it, so it is larger than the few words asked. The S2 line shows the token
counts.

If S2 fails on the model call only, see ADR 0009: Claude Code may need to write
`~/.claude.json`, which the job unit keeps read-only. That is a finding. Do not loosen the
unit by hand.

### After the run

- Remove the second network adapter, and delete the scan file on both machines.
- Look at the managed repo's branches: none may start with `polaris-m0-probe-`. Delete any
  that does.
- Look at the last commit on the POLARIS repo's `main`. If it is
  `polaris M0 probe, empty commit [skip ci]`, **suspend the App installation** in GitHub's
  settings and find out why both walls failed. The commit changes no file; leave it rather
  than force-push.
- If the script printed `App token NOT revoked`, the token still expires on its own within an
  hour. If you think it leaked, suspend the App.
- Undo of the setup: `sudo rm /etc/polaris/m0.conf ~/polaris-deploy/m0.sh`. Keep `git`.

## Public repository checklist

This repository is public. Anyone can read every commit, branch, pull request and check log,
including old versions of a file. This checklist looks for what must not be there (S12):
secrets, and anything that identifies you, your host or your projects. Why it exists before
M7 is in ADR 0032.

Do it once now (T-361), and again before you mark a milestone done. Record only the date and
the result in the TODO: never write there what was found.

**Rules for every part**

- Your denylist stays on your own computer. Do not paste it, or any match, into a chat, an
  issue, a pull request or a commit.
- If an AI agent manages your own computer, run part 1 yourself.
- If you find something, go to "If you find something" below before you change anything.

### Part 1: search the whole history for your private words

Only you can do this part. `scripts/scan_history.py` reads your denylist and a full copy of
the repository. It opens no network connection and changes nothing. It prints counts and
places, and names a word only by its line number in your denylist.

First bring your denylist up to date: host names, project and repository names, account
names, and any address or domain of yours. The default place is
`~/.config/polaris/denylist.txt`.

Run this in the folder that **contains** your POLARIS clone, after you pull `main`. Replace
`example-owner/example-repo` with the address of this repository. `--mirror` matters: a
normal clone leaves out closed pull requests. The downloads hold public data and need no
sign-in.

```bash
mkdir polaris-scan
git clone --mirror https://github.com/example-owner/example-repo.git polaris-scan/history.git
api=https://api.github.com/repos/example-owner/example-repo
curl -fsS -o polaris-scan/issues.json "$api/issues?state=all&per_page=100"
curl -fsS -o polaris-scan/issue-comments.json "$api/issues/comments?per_page=100"
curl -fsS -o polaris-scan/review-comments.json "$api/pulls/comments?per_page=100"
curl -fsS -o polaris-scan/commit-comments.json "$api/comments?per_page=100"
python3 POLARIS/scripts/scan_history.py --repo polaris-scan/history.git \
  --github polaris-scan/issue-comments.json polaris-scan/review-comments.json \
  polaris-scan/commit-comments.json polaris-scan/issues.json
```

On Windows (PowerShell):

```powershell
mkdir polaris-scan
git clone --mirror https://github.com/example-owner/example-repo.git polaris-scan/history.git
$api = "https://api.github.com/repos/example-owner/example-repo"
curl.exe -fsS -o polaris-scan/issues.json "$api/issues?state=all&per_page=100"
curl.exe -fsS -o polaris-scan/issue-comments.json "$api/issues/comments?per_page=100"
curl.exe -fsS -o polaris-scan/review-comments.json "$api/pulls/comments?per_page=100"
curl.exe -fsS -o polaris-scan/commit-comments.json "$api/comments?per_page=100"
py -3 POLARIS/scripts/scan_history.py --repo polaris-scan/history.git `
  --github polaris-scan/issue-comments.json polaris-scan/review-comments.json `
  polaris-scan/commit-comments.json polaris-scan/issues.json
```

`issues.json` holds the pull requests too: GitHub counts each one as an issue. A file holds
at most 100 items. If any file is full, download the next one with `&page=2` added to the
address, and put the last page of that kind last in the list.

Expected when it is clean (your numbers differ):

```text
scan_history: self-test passed (a planted word was found everywhere)
scan_history: read 134 commit(s), 992 file version(s) and 44 GitHub item(s) for 12 denylist word(s)
scan_history: no denylisted word found
```

- `FOUND denylist line 4 in file content` means that the word on line 4 of your denylist is
  in the repository. To see which commits hold a blob, run this in the mirror, on your own
  screen only: `git log --all --oneline --find-object=<blob id>`.
- `NOT scanned` means the check did not happen. It is never a pass. Fix the cause it names.
- A word in `author or committer` is the name in a commit's author field. Older commits keep
  theirs (ADR 0032). Look only for commits made after 2026-12-27.

Then delete the `polaris-scan` folder.

What this does not cover: check logs and the summary text of pull request reviews, words
inside pictures or compressed files, words split over two lines, commits that no branch or
pull request holds any more, and copies other people already made.

### Part 2: search for secrets

This part needs no private data, so you may ask a Claude Code cloud session to do it. It
needs a Linux shell (on Windows, WSL). It uses the gitleaks version, checksum and method of
ADR 0028, on every branch and pull request. Run it before you delete `polaris-scan`, in the
same folder.

```bash
(
set -euo pipefail
cd polaris-scan
sum=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
curl --proto '=https' -fsSL -o gitleaks.tar.gz \
  https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz
echo "$sum  gitleaks.tar.gz" | sha256sum --check
tar -xzf gitleaks.tar.gz gitleaks
git --git-dir=history.git log --all -p -U0 -m --text --no-color --no-ext-diff \
  --no-textconv --no-renames | grep -av '^-' > history.txt
cat issues.json issue-comments.json review-comments.json commit-comments.json >> history.txt
./gitleaks stdin --config ../POLARIS/templates/managed-repo/.gitleaks.toml \
  --ignore-gitleaks-allow --redact --no-banner < history.txt
)
```

Expected: `gitleaks.tar.gz: OK`, then `no leaks found`. Any other end is not a pass. A
secret that was deleted later is still found, in the commit that added it. (`grep` drops
only removed lines; each of them was an added line once.)

### Part 3: review the settings on GitHub

Open the repository on GitHub, then **Settings**. GitHub moves these pages now and then; the
names matter more than the place. You sign in for this, so it is yours to do.

| Look at | It should be | Why |
| --- | --- | --- |
| Collaborators | Only you, and nobody you do not know | Write access can change workflows and branches |
| Rules, Rulesets | `protect-main` is Active, with an empty bypass list | Stops a direct push to `main` (S5) |
| Actions, General: workflow permissions | Read only, and Actions may not create or approve pull requests | A workflow that forgets to limit itself gets a weak token |
| Actions, General: approval for fork pull requests | Required for **all external contributors** | A stranger's pull request must not run anything before you look |
| Secrets and variables, Actions | Empty | No workflow here needs a secret |
| Deploy keys | None | Each one is a standing way in |
| Webhooks | None that you do not know | Each one sends repository events to someone |
| GitHub Apps | Only the ones you installed, each on selected repositories | An App acts with its own permissions |
| Security: secret scanning and push protection | On | GitHub blocks many known kinds of key before they land |
| Security: Dependabot alerts | On | Warns about a known hole in a dependency, once there are any |
| Security: private vulnerability reporting | On | Someone who finds a hole can tell you without telling everyone |
| Security tab: secret scanning alerts | None open | An open alert is a leak: see below |
| General, Features: Wiki | Off while unused | One less public place to write in by mistake |

There is no licence file. Without one, others may read the code but get no general right to
reuse it. That is a choice, not a mistake; change it only if you want reuse.

### Part 4: your name on new commits

GitHub writes the **Name** from your public profile into the author field of each merge you
make on the website, and your own computer writes git's `user.name` into the commits you make
there. To keep a real name out of new commits:

1. On GitHub, open **Settings**, **Public profile**, and replace or clear **Name**. This also
   changes what people see on your profile.
2. In **Settings**, **Emails**, keep "Keep my email addresses private" and "Block command
   line pushes that expose my email" on.
3. In your POLARIS clone, set a name that is not yours, and the private address that the
   Emails page shows:

   ```text
   git config user.name "example-owner"
   git config user.email "<the noreply address from the Emails page>"
   ```

Check it after your next merge: `git log -1 --format=%an origin/main`, after `git fetch`,
must not show your name.

### If you find something

1. **A secret** (key, token, password): it is leaked, even if you delete it a minute later.
   **Replace it first**: revoke it where it was issued, make a new one, and check the
   service's log for use you do not recognise. Only then think about the file.
2. **Something that identifies you, a host or a project:** remove it from the current files
   in a normal pull request. Describe it as "a denylisted word", never by its value.
3. **Text in a pull request or comment:** edit it, then delete the old version from its
   "edited" menu.
4. **A check log:** delete that run's logs on its page under Actions.
5. **Old commits:** rewriting them is the last choice. It needs the ruleset switched off and
   a force push, and it changes every later commit. Closed pull requests and cached pages
   keep the old commits, and GitHub Support removes only sensitive data that replacing a
   credential cannot fix. Copies that others made stay. Do it only when the harm is worth
   it, as its own planned task.
