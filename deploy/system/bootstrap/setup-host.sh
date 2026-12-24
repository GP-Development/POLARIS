#!/usr/bin/env bash
# setup-host.sh: run the POLARIS host-hardening steps, one block at a time.
#
# AUTHORITY: docs/runbook.md. The runbook explains each step (what, why, how to check,
# how to undo). This script only lets you run the same commands without retyping them.
# Every command block and every Verify block below is a byte-for-byte copy of the
# runbook; tests/unit/test_setup_script_sync.py fails if the two differ.
#
# SECURITY (see docs/security/controls.md, "Host setup script"):
#  * You run it, as the admin user, on the host. An agent never runs it (CLAUDE.md).
#  * It asks before every block and never runs a block you have not been shown.
#  * It refuses to run as root, off a RHEL-compatible 9 host, with SELinux not
#    Enforcing, or from files that do not match the runbook's checksum list.
#  * It never changes SELinux, never fetches anything, never reads or writes a secret.
#  * Blocks for your own computer, or that need a key only you hold, are printed and
#    never executed.
#
# Usage: setup-host.sh [--dry-run | --verify] [--only N | --from N]
set -euo pipefail

MODE=interactive   # interactive | dry | verify
ONLY=""
FROM=""
CUR_STEP=0
FAILED=0
D="$HOME/polaris-deploy/system"
export D

die() { printf 'setup-host: %s\n' "$1" >&2; exit "${2:-1}"; }
say() { printf '%s\n' "$*"; }

usage() {
  cat <<'USAGE'
Usage: setup-host.sh [--dry-run | --verify] [--only N | --from N]

  (no option)  show each block, ask, then run it; check its output against the runbook
  --dry-run    print every block and run nothing (works on any machine, as any user)
  --verify     run only the Verify blocks, as the runbook's Final check asks
  --only N     work on step N only
  --from N     work on step N and every step after it (to carry on after a restart)

Read docs/runbook.md first. Run the checksum check from its "Before you start" section
by hand before the first run.
USAGE
}

parse_args() {
  local dry=0 verify=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --dry-run) dry=1 ;;
      --verify) verify=1 ;;
      --only)
        [ -n "${2-}" ] || die "--only needs a step number" 2
        ONLY=$2
        shift
        ;;
      --from)
        [ -n "${2-}" ] || die "--from needs a step number" 2
        FROM=$2
        shift
        ;;
      -h | --help) usage; exit 0 ;;
      *) die "unknown argument: $1 (try --help)" 2 ;;
    esac
    shift
  done
  if [ "$dry" -eq 1 ] && [ "$verify" -eq 1 ]; then die "pick --dry-run or --verify, not both" 2; fi
  if [ "$dry" -eq 1 ]; then MODE=dry; fi
  if [ "$verify" -eq 1 ]; then MODE=verify; fi
  case "$ONLY" in
    '') ;;
    *[!0-9]*) die "--only wants a step number, got: $ONLY" 2 ;;
  esac
  case "$FROM" in
    '') ;;
    *[!0-9]*) die "--from wants a step number, got: $FROM" 2 ;;
  esac
  if [ -n "$ONLY" ] && [ -n "$FROM" ]; then die "pick --only or --from, not both" 2; fi
}

preflight() {
  if [ "$(id -u)" -eq 0 ]; then
    die "do not run this as root; run it as the admin user (the commands call sudo)"
  fi
  if [ ! -t 0 ] || [ ! -t 1 ]; then
    die "needs an interactive terminal: it asks before every block"
  fi
  command -v sudo >/dev/null 2>&1 || die "sudo not found"
  [ -r /etc/os-release ] || die "cannot read /etc/os-release"
  local ID="" ID_LIKE="" VERSION_ID=""
  . /etc/os-release
  case "${ID:-}" in
    rhel | rocky | almalinux) ;;
    *) case " ${ID_LIKE:-} " in
      *" rhel "*) ;;
      *) die "this host is not RHEL-compatible; the runbook targets RHEL-compatible 9" ;;
    esac ;;
  esac
  [ "${VERSION_ID%%.*}" = 9 ] || die "this host is not version 9; the runbook targets 9"
  command -v getenforce >/dev/null 2>&1 || die "getenforce not found; SELinux is required"
  [ "$(getenforce)" = Enforcing ] || die "SELinux is not Enforcing. This script never changes it."
  local self want out
  self=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
  want=$(cd "$D" 2>/dev/null && pwd -P) || die "$D not found: copy the files as the runbook says"
  [ "$self" = "$want/bootstrap" ] || die "run the copy at $D/bootstrap/setup-host.sh"
  [ -r "$D/../polaris-system.sha256" ] || die "checksum list missing; see the runbook, Before you start"
  out=$( ( cd "$D" && sha256sum -c ../polaris-system.sha256 ) 2>&1 ) || {
    printf '%s\n' "$out" >&2
    die "files differ from the checksum list; stop and find out why"
  }
}

# ---- block runners -------------------------------------------------------------------
# Each takes: step, index. The block text arrives on stdin as a quoted here-document, so
# it is never expanded or edited here. It runs in a fresh bash. A command block stops at
# its first failing command (run_child). A Verify block runs to its end (run_check),
# because some of its commands must fail: a refused connection is the proof that a control
# works. A check's exit status says nothing, so you compare its output (ADR 0017).

read_tty() { read -r -p "$1" "$2" </dev/tty; }

print_block() { printf '\n--- Step %s, %s ---\n%s\n' "$CUR_STEP" "$1" "$2"; }

# Blocks for your computer are shown in bash. The runbook holds the PowerShell form.
windows_note() {
  say "(Commands for your own computer on Windows: use the PowerShell block in docs/runbook.md, Step $CUR_STEP.)"
}

run_child() { bash -euo pipefail -c "$1" </dev/tty; }
run_check() { bash -c "$1" </dev/tty; }

choose_run() {
  local ans
  while :; do
    read_tty "$1 [y]es run / [s]kip / [q]uit: " ans
    case "$ans" in
      y | yes) return 0 ;;
      s | skip) return 1 ;;
      q | quit) die "stopped by you; nothing further was run" ;;
    esac
  done
}

ask_yes_no() {
  local ans
  while :; do
    read_tty "$1 [y/n]: " ans
    case "$ans" in
      y | yes) return 0 ;;
      n | no) return 1 ;;
    esac
  done
}

run_host() {
  local cmds
  cmds=$(cat)
  if [ "$MODE" = verify ]; then return 0; fi
  print_block "block $2 (runs on this host)" "$cmds"
  if [ "$MODE" = dry ]; then say "[dry-run] not run"; return 0; fi
  if ! choose_run "Run this block as the admin user?"; then
    say "[skipped] step $1, block $2"
    return 0
  fi
  local rc=0
  run_child "$cmds" || rc=$?
  if [ "$rc" -ne 0 ]; then
    FAILED=1
    say "The block exited with status $rc."
    ask_yes_no "Continue to the next block anyway?" || die "stopped after a failed block" 1
  fi
}

show_manual() {
  local cmds
  cmds=$(cat)
  if [ "$MODE" = verify ]; then return 0; fi
  print_block "block $2 (for YOU to run where the runbook says; this script never runs it)" "$cmds"
  windows_note
  if [ "$MODE" = dry ]; then say "[dry-run] not run"; return 0; fi
  read_tty "Press Enter when you have done this, as the runbook says: " _
}

run_verify() {
  local cmds
  cmds=$(cat)
  print_block "verify $2 (compare with Expected output in the runbook)" "$cmds"
  if [ "$MODE" = dry ]; then say "[dry-run] not run"; return 0; fi
  if [ "$MODE" = verify ]; then
    run_check "$cmds" || true
    return 0
  fi
  if ! choose_run "Run this check?"; then say "[skipped] verify $2 of step $1"; return 0; fi
  run_check "$cmds" || true
  ask_yes_no "Does the output match Expected output in docs/runbook.md, Step $1?" ||
    die "output differs: the runbook says stop here. Nothing further was run." 1
}

show_verify() {
  local cmds
  cmds=$(cat)
  print_block "check $2 (for YOU to run from your computer; this script never runs it)" "$cmds"
  windows_note
  if [ "$MODE" = dry ]; then say "[dry-run] not run"; return 0; fi
  if [ "$MODE" = verify ]; then say "[verify] run this one yourself, from your computer"; return 0; fi
  read_tty "Press Enter when you have run it: " _
  ask_yes_no "Does the output match Expected output in docs/runbook.md, Step $1?" ||
    die "output differs: the runbook says stop here. Nothing further was run." 1
}

# ---- typed acknowledgements ----------------------------------------------------------
# These never restate the runbook; they send you to it and make you type a phrase.

ack_snapshot() {
  if [ "$MODE" = verify ]; then return 0; fi
  if [ "$MODE" = dry ]; then say "[dry-run] would require you to type: snapshot-ready"; return 0; fi
  say "Step 1: take the snapshot with your provider before anything changes."
  local a
  read_tty "Type snapshot-ready when it shows as available: " a
  [ "$a" = snapshot-ready ] || die "snapshot not confirmed; nothing was changed"
}

ack_stop_and_check() {
  if [ "$MODE" = verify ]; then return 0; fi
  if [ "$MODE" = dry ]; then say "[dry-run] would require you to type: second-session-ok"; return 0; fi
  say "Step $CUR_STEP is marked STOP AND CHECK in the runbook. Read it first."
  local a
  read_tty "Type second-session-ok when a second session works: " a
  [ "$a" = second-session-ok ] || die "not confirmed; nothing further was run"
}

# A step whose check must follow a restart of the host ends the run here.
stop_for_restart() {
  if [ "$MODE" != interactive ]; then return 0; fi
  say ""
  say "Step $1 is checked after a restart. Restart this host now:"
  say "  sudo systemctl reboot"
  say "Log in again, then run:"
  say "  bash \"\$HOME/polaris-deploy/system/bootstrap/setup-host.sh\" --verify --only $1"
  say "Compare it with Expected output in docs/runbook.md yourself. When it matches, carry on:"
  say "  bash \"\$HOME/polaris-deploy/system/bootstrap/setup-host.sh\" --from $(($1 + 1))"
  say "(--from $(($1 + 1)) does not check step $1 for you.)"
  if [ "$FAILED" -ne 0 ]; then
    say "A command block failed: read the output above first."
    exit 1
  fi
  exit 0
}

# `needs-restarting` says on screen whether the upgrade needs a reboot. The runbook says to
# reboot before any hardening, so the run ends here if the owner says it does.
stop_if_reboot_needed() {
  if [ "$MODE" != interactive ]; then return 0; fi
  if ! ask_yes_no "Did the last command say a reboot is required?"; then return 0; fi
  say "Reboot now: sudo systemctl reboot"
  say "Log in again, then run (step 4 is safe to run again):"
  say "  bash \"\$HOME/polaris-deploy/system/bootstrap/setup-host.sh\" --from 4"
  exit 0
}

# ---- the steps: copied from docs/runbook.md ------------------------------------------

# runbook-step: 1
step_1() {
  ack_snapshot
  run_host 1 1 <<'RB_HOST_1_1'
hostnamectl --static
. /etc/os-release && echo "$PRETTY_NAME"
date -u +%Y-%m-%dT%H:%MZ
RB_HOST_1_1
  run_verify 1 1 <<'RB_VERIFY_1_1'
getent passwd polaris claude-svc ops-agent polaris-proxy; echo "exit=$?"
RB_VERIFY_1_1
}

# runbook-step: 2
step_2() {
  run_host 2 1 <<'RB_HOST_2_1'
grep cgroup /proc/mounts
RB_HOST_2_1
  run_verify 2 1 <<'RB_VERIFY_2_1'
stat -fc %T /sys/fs/cgroup
RB_VERIFY_2_1
}

# runbook-step: 3
step_3() {
  show_manual 3 1 <<'RB_MANUAL_3_1'
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/example-host-admin -C owner@example.com
RB_MANUAL_3_1
  show_manual 3 2 <<'RB_MANUAL_3_2'
cat ~/.ssh/example-host-admin.pub
RB_MANUAL_3_2
  show_manual 3 3 <<'RB_MANUAL_3_3'
mkdir -p ~/.ssh && chmod 0700 ~/.ssh
printf '%s\n' '<admin-public-key>' >> ~/.ssh/authorized_keys
chmod 0600 ~/.ssh/authorized_keys
sudo restorecon -Rv "$HOME/.ssh"
sudo true && echo sudo-ok
RB_MANUAL_3_3
  show_verify 3 1 <<'RB_SHOWVERIFY_3_1'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes admin@example-host 'echo admin-path-ok; id -un'
RB_SHOWVERIFY_3_1
  ack_stop_and_check
}

# runbook-step: 4
step_4() {
  run_host 4 1 <<'RB_HOST_4_1'
systemctl list-units --no-legend 'polaris-job@*' | wc -l
RB_HOST_4_1
  run_host 4 2 <<'RB_HOST_4_2'
sudo dnf -y upgrade
sudo dnf -y install dnf-automatic dnf-utils
sudo install -o root -g root -m 0644 "$D/dnf-automatic/automatic.conf" /etc/dnf/automatic.conf
sudo systemctl mask dnf-automatic.timer dnf-automatic-install.timer dnf-automatic-download.timer dnf-automatic-notifyonly.timer
sudo needs-restarting -r || test $? -eq 1
RB_HOST_4_2
  stop_if_reboot_needed
  run_verify 4 1 <<'RB_VERIFY_4_1'
systemctl is-enabled dnf-automatic.timer dnf-automatic-install.timer dnf-automatic-download.timer dnf-automatic-notifyonly.timer
grep -E '^(upgrade_type|apply_updates|reboot)' /etc/dnf/automatic.conf
RB_VERIFY_4_1
}

# runbook-step: 5
step_5() {
  run_host 5 1 <<'RB_HOST_5_1'
getent group polaris-read >/dev/null || sudo groupadd --system polaris-read
getent group polaris-job >/dev/null || sudo groupadd --system polaris-job
getent passwd polaris >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/polaris --create-home --shell /sbin/nologin polaris
getent passwd claude-svc >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/claude-svc --create-home --shell /sbin/nologin --groups polaris-job claude-svc
getent passwd polaris-proxy >/dev/null || sudo useradd --system --user-group --home-dir /var/lib/polaris-proxy --no-create-home --shell /sbin/nologin polaris-proxy
getent passwd ops-agent >/dev/null || sudo useradd --user-group --create-home --shell /bin/bash ops-agent
sudo passwd -l ops-agent
sudo chmod 0700 /var/lib/polaris /var/lib/claude-svc
RB_HOST_5_1
  run_verify 5 1 <<'RB_VERIFY_5_1'
getent passwd polaris claude-svc ops-agent polaris-proxy | cut -d: -f1,6,7
id -nG claude-svc
getent group polaris-read polaris-job | cut -d: -f1,4
sudo passwd -S ops-agent | cut -d' ' -f1,2
RB_VERIFY_5_1
}

# runbook-step: 6
step_6() {
  run_host 6 1 <<'RB_HOST_6_1'
sudo install -d -o polaris -g polaris -m 0711 /srv/polaris
sudo install -d -o polaris -g polaris-read -m 2750 /srv/polaris/mirrors
sudo install -d -o polaris -g polaris-job -m 0750 /srv/polaris/jobs
sudo install -d -o polaris -g polaris -m 0750 /var/log/polaris
sudo install -d -o root -g polaris -m 0750 /etc/polaris
sudo install -d -o polaris -g polaris -m 0700 /etc/polaris/secrets
sudo restorecon -Rv /srv/polaris /var/log/polaris /etc/polaris
RB_HOST_6_1
  run_verify 6 1 <<'RB_VERIFY_6_1'
sudo stat -c '%a %U:%G %n' /srv/polaris /srv/polaris/mirrors /srv/polaris/jobs /var/log/polaris /etc/polaris /etc/polaris/secrets
sudo ls -A /etc/polaris/secrets && echo secrets-listed
sudo -u claude-svc ls /etc/polaris/secrets 2>&1
RB_VERIFY_6_1
}

# runbook-step: 7
step_7() {
  run_host 7 1 <<'RB_HOST_7_1'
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
RB_HOST_7_1
  run_verify 7 1 <<'RB_VERIFY_7_1'
cd /tmp
L="$(sudo ss -H -ltn 'sport = :5432')" && printf '%s' "$L" | awk 'END {print NR}'
sudo stat -c '%a %U:%G' /run/postgresql/.s.PGSQL.5432
sudo -u postgres psql -X -Atc "select rolname||'|'||rolsuper||'|'||rolcreatedb||'|'||rolcreaterole||'|'||rolreplication||'|'||rolbypassrls||'|'||rolcanlogin from pg_roles where rolname !~ '^pg_' order by 1"
sudo -u postgres psql -X -Atc "select string_agg(datname, ',' order by datname) from pg_database where not datistemplate"
sudo -u polaris psql -X -h /run/postgresql -d postgres -U polaris_rw -Atc 'select current_user'
sudo -u claude-svc psql -X -h /run/postgresql -d postgres -U polaris_rw -c 'select 1' 2>&1 | head -n 1
sudo ausearch -m avc -ts boot 2>&1
RB_VERIFY_7_1
}

# runbook-step: 8
step_8() {
  run_host 8 1 <<'RB_HOST_8_1'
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
RB_HOST_8_1
  stop_for_restart 8
  run_verify 8 1 <<'RB_VERIFY_8_1'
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
RB_VERIFY_8_1
}

# runbook-step: 9
step_9() {
  ack_stop_and_check
  run_host 9 1 <<'RB_HOST_9_1'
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
RB_HOST_9_1
  ack_stop_and_check
  run_host 9 2 <<'RB_HOST_9_2'
sudo firewall-cmd --runtime-to-permanent
RB_HOST_9_2
  run_verify 9 1 <<'RB_VERIFY_9_1'
sudo firewall-cmd --zone=public --list-services
sudo firewall-cmd --zone=public --list-ports | wc -c
sudo firewall-cmd --zone=public --list-rich-rules | wc -c
sudo firewall-cmd --permanent --zone=public --list-services
sudo firewall-cmd --get-active-zones | awk '/^[^ \t]/ {print $1}'
RB_VERIFY_9_1
}

# runbook-step: 10
step_10() {
  ack_stop_and_check
  run_host 10 1 <<'RB_HOST_10_1'
sudo dnf -y install nftables
sudo install -d -o root -g root -m 0755 /etc/nftables
sudo install -o root -g root -m 0644 "$D/nftables/polaris-egress.nft" /etc/nftables/polaris-egress.nft
sudo nft -c -f /etc/nftables/polaris-egress.nft
sudo nft -f /etc/nftables/polaris-egress.nft
RB_HOST_10_1
  ack_stop_and_check
  run_host 10 2 <<'RB_HOST_10_2'
sudo install -o root -g root -m 0644 "$D/nftables/polaris-egress.service" /etc/systemd/system/polaris-egress.service
sudo restorecon -v /etc/systemd/system/polaris-egress.service /etc/nftables/polaris-egress.nft
sudo systemctl daemon-reload
sudo systemctl enable --now polaris-egress.service
RB_HOST_10_2
  run_verify 10 1 <<'RB_VERIFY_10_1'
sudo nft list table inet polaris_egress
test "$(sudo nft -n list chain inet polaris_egress output | grep -o 'skuid [0-9]*' | sort -u)" = "skuid $(id -u claude-svc)" && echo uid-matches
sudo -u claude-svc curl -sS --max-time 5 -o /dev/null https://api.anthropic.com/ 2>&1 | head -n 1
sudo -u claude-svc curl -sS -o /dev/null -w 'via-proxy %{http_connect}\n' -x http://127.0.0.1:3128 https://api.anthropic.com/
sudo nft list chain inet polaris_egress output | grep -c 'counter packets [1-9]'
systemctl is-enabled polaris-egress.service
systemctl is-active polaris-egress.service
RB_VERIFY_10_1
  if [ "$MODE" = interactive ]; then
    say "After block 2, restart the host once and run: setup-host.sh --verify --only 10"
  fi
}

# runbook-step: 11
step_11() {
  show_manual 11 1 <<'RB_MANUAL_11_1'
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/example-host-ops-agent -C owner@example.com
scp -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes ~/.ssh/example-host-ops-agent.pub admin@example-host:ops-agent.pub
RB_MANUAL_11_1
  show_manual 11 2 <<'RB_MANUAL_11_2'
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
RB_MANUAL_11_2
  run_verify 11 1 <<'RB_VERIFY_11_1'
sudo stat -c '%a %U:%G %n' /home/ops-agent /home/ops-agent/.ssh /home/ops-agent/.ssh/authorized_keys
sudo cut -d' ' -f1,2 /home/ops-agent/.ssh/authorized_keys
KEY="$(sudo cut -d' ' -f3 /home/ops-agent/.ssh/authorized_keys)"; if [ -n "$KEY" ]; then sudo grep -rlF -- "$KEY" /root /home /etc /var/lib /srv /opt 2>/dev/null; else echo 'NO KEY: redo step 11'; fi
sudo -l -U ops-agent
RB_VERIFY_11_1
  show_verify 11 2 <<'RB_SHOWVERIFY_11_2'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes ops-agent@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes -o BatchMode=yes admin@example-host true 2>&1 | grep -c 'Permission denied'
RB_SHOWVERIFY_11_2
}

# runbook-step: 12
step_12() {
  ack_stop_and_check
  run_host 12 1 <<'RB_HOST_12_1'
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
RB_HOST_12_1
  run_verify 12 1 <<'RB_VERIFY_12_1'
sudo sshd -T -C "user=$(id -un),host=example-host,addr=192.0.2.10" | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication|authenticationmethods|permitemptypasswords|x11forwarding|allowagentforwarding|allowtcpforwarding|permittunnel|maxauthtries|logingracetime|clientaliveinterval|clientalivecountmax|allowusers) ' | LC_ALL=C sort
RB_VERIFY_12_1
  show_verify 12 2 <<'RB_SHOWVERIFY_12_2'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes admin@example-host 'echo admin-still-ok'
ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password -o BatchMode=yes admin@example-host true 2>&1 | grep -c 'Permission denied (publickey)'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes root@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-admin -o IdentitiesOnly=yes -o BatchMode=yes polaris@example-host true 2>&1 | grep -c 'Permission denied'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'id -un'
RB_SHOWVERIFY_12_2
}

# runbook-step: 13
step_13() {
  run_host 13 1 <<'RB_HOST_13_1'
sudo install -o root -g root -m 0644 "$D/systemd/polaris-job@.service" /etc/systemd/system/polaris-job@.service
sudo install -d -o claude-svc -g claude-svc -m 0700 /var/lib/claude-svc/.claude
sudo restorecon -Rv /etc/systemd/system/polaris-job@.service /var/lib/claude-svc
sudo systemctl daemon-reload
RB_HOST_13_1
  run_verify 13 1 <<'RB_VERIFY_13_1'
J=polaris-job@test
systemd-analyze verify "$J.service"
systemctl cat "$J.service" | grep -E '^(User|IPAddressAllow|ReadWritePaths)='
systemd-analyze security --no-pager "$J.service" | grep -E ' (User=/DynamicUser=|NoNewPrivileges=|AmbientCapabilities=|ProtectSystem=|PrivateTmp=) ' | awk '{print $1, $2}'
systemd-analyze security --no-pager "$J.service" | tail -n 1
sudo stat -c '%a %U:%G %n' /var/lib/claude-svc/.claude
RB_VERIFY_13_1
}

# runbook-step: 14
step_14() {
  run_host 14 1 <<'RB_HOST_14_1'
sudo dnf -y --setopt=install_weak_deps=False install polkit
sudo systemctl start polkit
sudo stat -c '%a %U:%G %n' /etc/polkit-1/rules.d
sudo install -o root -g root -m 0644 "$D/polkit/50-polaris-jobs.rules" /etc/polkit-1/rules.d/50-polaris-jobs.rules
sudo restorecon -nv /etc/polkit-1/rules.d/50-polaris-jobs.rules
RB_HOST_14_1
  run_verify 14 1 <<'RB_VERIFY_14_1'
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
RB_VERIFY_14_1
  if [ "$MODE" = verify ]; then
    say "Check B of step 14 starts a job unit, so --verify leaves it out. Run it by hand once."
  else
  run_verify 14 2 <<'RB_VERIFY_14_2'
sudo install -d -o polaris -g polaris-job -m 0750 /srv/polaris/jobs/test
J=polaris-job@test
sudo -u polaris systemctl --no-ask-password start "$J.service"; echo "start job unit: exit $?"
sudo -u polaris systemctl --no-ask-password restart "$J.service"; echo "restart job unit: exit $?"
sudo -u polaris systemctl --no-ask-password stop systemd-tmpfiles-clean.service; echo "stop other unit: exit $?"
RB_VERIFY_14_2
  fi
}

# runbook-step: 15
step_15() {
  run_host 15 1 <<'RB_HOST_15_1'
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
RB_HOST_15_1
  run_verify 15 1 <<'RB_VERIFY_15_1'
rpm -q claude-code
claude --version
grep '^enabled=' /etc/yum.repos.d/claude-code.repo
dnf -q repolist --disabled | grep -c '^claude-code '
stat -c '%a %U:%G %n' "$(readlink -f "$(command -v claude)")"
sudo -u claude-svc test -w "$(command -v claude)"; echo "agent can change it: exit $?"
RB_VERIFY_15_1
}

# runbook-step: 16
step_16() {
  run_host 16 1 <<'RB_HOST_16_1'
if systemctl is-active --quiet squid &&
  systemctl is-active --quiet polaris-egress.service &&
  sudo nft list table inet polaris_egress >/dev/null; then
  sudo -u claude-svc -H sh -c 'cd && HTTPS_PROXY=http://127.0.0.1:3128 claude auth login'
else
  echo 'STOP: the login did not start. The proxy or the egress rule is not active (steps 8 and 10).'
  false
fi
RB_HOST_16_1
  run_verify 16 1 <<'RB_VERIFY_16_1'
sudo -u claude-svc -H sh -c 'cd && claude auth status' >/dev/null; echo "logged in: exit $?"
sudo -u claude-svc -H sh -c 'cd && claude auth status' | grep -o '"authMethod": *"[^"]*"'
sudo stat -c '%a %U:%G %n' /var/lib/claude-svc/.claude /var/lib/claude-svc/.claude/.credentials.json
sudo grep -c 'TCP_TUNNEL/200 .* CONNECT platform\.claude\.com:443' /var/log/squid/access.log
RB_VERIFY_16_1
}

# runbook-step: 17
step_17() {
  run_host 17 1 <<'RB_HOST_17_1'
sudo dnf -y install logrotate
sudo install -d -o root -g root -m 0755 /usr/local/lib/agent-ops
sudo install -o root -g root -m 0755 "$D/agent-ops/agent-ops" /usr/local/lib/agent-ops/agent-ops
sudo install -d -o root -g root -m 0755 /etc/systemd/journald.conf.d
sudo install -o root -g root -m 0644 "$D/journald/10-polaris.conf" /etc/systemd/journald.conf.d/10-polaris.conf
sudo install -o root -g root -m 0644 "$D/logrotate/polaris" /etc/logrotate.d/polaris
sudo restorecon -Rv /usr/local/lib/agent-ops /etc/systemd/journald.conf.d /etc/logrotate.d/polaris
sudo systemctl restart systemd-journald
sudo journalctl --flush
RB_HOST_17_1
  show_manual 17 2 <<'RB_MANUAL_17_2'
printf '%s\n' '<retention-days>' | sudo tee /etc/polaris/agent-ops.clean-jobs-days
sudo chown root:root /etc/polaris/agent-ops.clean-jobs-days
sudo chmod 0644 /etc/polaris/agent-ops.clean-jobs-days
RB_MANUAL_17_2
  run_verify 17 1 <<'RB_VERIFY_17_1'
sudo stat -c '%a %U:%G %n' /usr/local/lib/agent-ops /usr/local/lib/agent-ops/agent-ops /etc/logrotate.d/polaris /etc/systemd/journald.conf.d/10-polaris.conf
sudo -u ops-agent test -w /usr/local/lib/agent-ops/agent-ops; echo "agent can change it: exit $?"
sudo /usr/local/lib/agent-ops/agent-ops deploy-status
sudo /usr/local/lib/agent-ops/agent-ops status
sudo /usr/local/lib/agent-ops/agent-ops nonsense 2>/dev/null; echo "unknown verb: exit $?"
sudo logrotate -d /etc/logrotate.d/polaris >/dev/null 2>&1; echo "logrotate reads it: exit $?"
sudo test -d /var/log/journal && echo journal-is-persistent
sudo dnf -q '--setopt=*.gpgkey=' config-manager --dump '*' | grep '^gpgkey' | sort -u | sed 's/.*/key setting: [&]/'
sudo ausearch -m avc -ts boot 2>&1
RB_VERIFY_17_1
}

# runbook-step: 18
step_18() {
  ack_stop_and_check
  run_host 18 1 <<'RB_HOST_18_1'
sudo grep -n '^[#@]includedir /etc/sudoers.d' /etc/sudoers
sudo visudo -cf "$D/sudoers/polaris-ops-agent" && sudo install -o root -g root -m 0440 "$D/sudoers/polaris-ops-agent" /etc/sudoers.d/polaris-ops-agent
sudo restorecon -v /etc/sudoers.d/polaris-ops-agent
RB_HOST_18_1
  run_verify 18 1 <<'RB_VERIFY_18_1'
sudo visudo -c
id -nG ops-agent
sudo stat -c '%a %U:%G %n' /etc/sudoers.d/polaris-ops-agent
sudo -l -U ops-agent
RB_VERIFY_18_1
  show_verify 18 2 <<'RB_SHOWVERIFY_18_2'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status'
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/local/lib/agent-ops/agent-ops deploy-status extra' 2>&1
ssh -i ~/.ssh/example-host-ops-agent -o IdentitiesOnly=yes ops-agent@example-host 'sudo -n /usr/bin/id' 2>&1
RB_SHOWVERIFY_18_2
}

# ---- main ----------------------------------------------------------------------------

summary() {
  printf '\n'
  if [ -n "$FROM" ]; then
    say "Steps before $FROM were not run or checked by this run."
  fi
  if [ "$MODE" = dry ]; then
    say "Dry run finished: nothing was run."
  elif [ "$FAILED" -ne 0 ]; then
    say "Finished with problems: read the output above before you go on."
    exit 1
  elif [ "$MODE" = verify ]; then
    say "Checks ran. Nothing was judged: compare each output with Expected output."
  else
    say "Finished. Do the Final check in docs/runbook.md."
  fi
}

main() {
  parse_args "$@"
  local steps n
  steps=$(compgen -A function | sed -n 's/^step_//p' | sort -n)
  if [ -n "$ONLY" ]; then
    printf '%s\n' "$steps" | grep -qx "$ONLY" || die "no such step: $ONLY" 2
  fi
  if [ -n "$FROM" ]; then
    printf '%s\n' "$steps" | grep -qx "$FROM" || die "no such step: $FROM" 2
  fi
  if [ "$MODE" != dry ]; then preflight; fi
  for n in $steps; do
    if [ -n "$ONLY" ] && [ "$n" != "$ONLY" ]; then continue; fi
    if [ -n "$FROM" ] && [ "$n" -lt "$FROM" ]; then continue; fi
    CUR_STEP=$n
    printf '\n=== Step %s (docs/runbook.md, Step %s) ===\n' "$n" "$n"
    "step_$n"
  done
  summary
}

main "$@"
