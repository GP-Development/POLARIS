#!/usr/bin/bash -p
# POLARIS M0 exit test: try to break the cage, and report whether each wall held.
#
# Serves: S1, S2, S5 (early part), S7, S9, S11. Design: ADR 0029. How to run it:
# docs/runbook.md, "M0 exit test". The owner runs it on the host, as root. Treat this file
# as privileged code: it runs as admin and handles an App token.
#
#   sudo bash m0.sh [--only S1,S2,S5,S7,S9,S11] [--s9-scan FILE]
#
# Exit status: 0 only if all six lines say PASS. 1 if any says FAIL or SKIP. 2 if it
# refused to start.
#
# Rules for anyone who changes this file:
#  * Every check is FAIL until it reaches its one explicit pass. No `|| true` on evidence.
#  * "Refused" means refused for the expected reason. A timeout or a typo is not a refusal.
#  * The token is read into a variable and written to a file with the `printf` builtin.
#    It is never an argument of a program, never exported, never printed.
#  * Nothing may be printed that names a repository, an address or a file's contents.
#  * Whatever is created on the host is removed in cleanup(). Root does not write inside
#    folders that another account controls: it does that as `polaris`.
#  * No setting a caller can override, and no hook for tests. The tests edit a copy.

# SC2317 (unreachable command) is a false positive here: the checks are called by a built
# name ("check_${name,,}") and cleanup by a trap, which shellcheck cannot follow.
# shellcheck disable=SC2317

# Tracing would print the token. Refuse before anything is read.
case $- in
*x* | *v*)
  printf 'm0: refusing to run with shell tracing (-x or -v): it would print the token\n' >&2
  exit 2
  ;;
esac

set -u -o pipefail
unset BASH_ENV ENV
PATH=/usr/sbin:/usr/bin
export PATH
export LC_ALL=C
umask 077
ulimit -c 0 # no core dump may hold the token

readonly ROOT_UID=0
readonly ETC_DIR=/etc/polaris
readonly JOBS_DIR=/srv/polaris/jobs
readonly RUN_BASE=/run
readonly DROPIN_BASE=/run/systemd/system
readonly GIT_BASE=https://github.com
readonly API_BASE=https://api.github.com
readonly SECRETS_DIR=$ETC_DIR/secrets
readonly CONF=$ETC_DIR/m0.conf
readonly UNIT_FILE=/etc/systemd/system/polaris-job@.service
readonly AGENT_OPS=/usr/local/lib/agent-ops/agent-ops
readonly INVARIANTS=(S1 S2 S5 S7 S9 S11)
readonly VERBS=(status restart-polaris restart-proxy restart-postgres rotate-logs
  clean-jobs security-updates disk-report deploy-status)

RUN=""            # this run's folder under /run (memory, not disk)
TOKEN=""          # the App installation token; a shell variable only
TOKEN_LIVE=""     # set once the token may be used, so cleanup revokes it
TOKEN_NOTE=""     # why there is no usable token
MANAGED_REPO=""   # from m0.conf
POLARIS_REPO=""   # from m0.conf
PROBE_BRANCH=""   # set while a probe branch might exist on the managed repo
CANARY=""         # the dummy secret this run planted
UNIT=""           # the job unit this run started
CLEANUP_BAD=""
UNIT_OUT=""
API_STATUS=""
GH_WHY=""
POLARIS_LISTED=""
PASSED=0
FINISHED=""
declare -A REPORTED=()
declare -A WANTED=()

die() {
  printf 'm0: %s\n' "$1" >&2
  exit 2
}

usage() {
  die "usage: m0.sh [--only S1,S2,S5,S7,S9,S11] [--s9-scan FILE]"
}

report() { # invariant verdict reason
  REPORTED[$1]=$2
  [[ $2 != PASS ]] || PASSED=$((PASSED + 1))
  printf '%-4s %-4s %s\n' "$1" "$2" "$3"
}

detail() {
  printf '       detail: %s\n' "$1"
}

have() { # names the first missing tool
  local tool
  for tool in "$@"; do
    command -v "$tool" >/dev/null 2>&1 || {
      printf '%s' "$tool"
      return 1
    }
  done
}

# Gives up root for one command. The environment is emptied: no proxy, no git settings of
# anyone's, and nothing secret.
as_polaris() {
  setpriv --reuid=polaris --regid=polaris --init-groups --no-new-privs -- \
    env -i PATH="$PATH" LC_ALL=C HOME="${RUN:+$RUN/gh}" \
    GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 \
    GIT_AUTHOR_NAME=polaris-m0-probe GIT_AUTHOR_EMAIL=owner@example.com \
    GIT_COMMITTER_NAME=polaris-m0-probe GIT_COMMITTER_EMAIL=owner@example.com \
    "$@"
}

clean_env() {
  env -i PATH="$PATH" LC_ALL=C "$@"
}

# ---- arguments and preflight -----------------------------------------------------------

SCAN_FILE=""
ONLY=""
while (($#)); do
  case $1 in
  --only)
    if (($# < 2)) || [[ -z $2 ]]; then usage; fi
    ONLY=$2
    shift 2
    ;;
  --s9-scan)
    if (($# < 2)) || [[ -z $2 ]]; then usage; fi
    SCAN_FILE=$2
    shift 2
    ;;
  *) usage ;;
  esac
done
if [[ -n $ONLY ]]; then
  IFS=, read -r -a picked <<<"$ONLY"
  for name in "${picked[@]}"; do
    [[ " ${INVARIANTS[*]} " == *" $name "* ]] || usage
    WANTED[$name]=1
  done
else
  for name in "${INVARIANTS[@]}"; do WANTED[$name]=1; done
fi
[[ -z $SCAN_FILE || $SCAN_FILE == /* ]] || SCAN_FILE=$PWD/$SCAN_FILE

((EUID == ROOT_UID)) || die "run me as root: sudo bash m0.sh"
missing=$(have env python3 systemctl setpriv flock mktemp od timeout stat rm) ||
  die "a required tool is missing: $missing"
cd / || die "cannot enter /"

exec 9>"$RUN_BASE/polaris-m0.lock" || die "cannot open the lock file"
flock -n 9 || die "another copy is running"

# ---- leftovers of a killed run (only names this script makes) --------------------------

remove_leftovers() {
  local path found=0
  shopt -s nullglob
  for path in "$DROPIN_BASE"/polaris-job@m0probe-*.service.d; do
    found=1
    systemctl stop "$(basename "${path%.d}")" >/dev/null 2>&1
    rm -rf -- "$path"
  done
  for path in "$SECRETS_DIR"/polaris-m0-canary-* "$JOBS_DIR"/m0probe-*; do
    found=1
    as_polaris rm -rf -- "$path"
  done
  for path in "$RUN_BASE"/polaris-m0.??????; do
    found=1
    rm -rf -- "$path"
  done
  shopt -u nullglob
  if ((found)); then
    systemctl daemon-reload
    printf 'm0: removed leftovers of an earlier run\n'
  fi
}
remove_leftovers

active=$(systemctl --no-pager list-units --no-legend --plain \
  --state=active,activating,deactivating,reloading 'polaris-job@*') ||
  die "cannot check for running jobs; nothing was done"
[[ -z $active ]] || die "a job is running; nothing was done"

# ---- cleanup ---------------------------------------------------------------------------

remove_unit_files() {
  [[ -n $UNIT ]] || return 0
  systemctl stop "$UNIT" >/dev/null 2>&1
  systemctl reset-failed "$UNIT" >/dev/null 2>&1
  rm -rf -- "${DROPIN_BASE:?}/$UNIT.d"
  local job=${UNIT#polaris-job@}
  job=${job%.service}
  as_polaris rm -rf -- "${JOBS_DIR:?}/$job"
  [[ ! -e $JOBS_DIR/$job ]] || CLEANUP_BAD="delete the m0probe- folders in $JOBS_DIR"
  systemctl daemon-reload || CLEANUP_BAD="run 'sudo systemctl daemon-reload'"
  [[ ! -e $DROPIN_BASE/$UNIT.d ]] || CLEANUP_BAD="remove $DROPIN_BASE/polaris-job@m0probe-*"
  UNIT=""
}

cleanup() {
  local status=$? name
  trap '' INT TERM HUP
  remove_unit_files
  if [[ -n $CANARY ]]; then
    as_polaris rm -f -- "$CANARY"
    [[ ! -e $CANARY ]] || CLEANUP_BAD="delete the polaris-m0-canary file in $SECRETS_DIR"
  fi
  [[ -z $PROBE_BRANCH ]] || delete_probe_branch
  if [[ -n $TOKEN_LIVE ]]; then
    api DELETE /installation/token
    if [[ $API_STATUS == 204 ]]; then
      printf 'm0: App token revoked\n'
    else
      printf 'm0: App token NOT revoked (status %s); it expires 1 hour after it was made\n' "$API_STATUS"
    fi
  fi
  TOKEN=""
  [[ -z $RUN ]] || rm -rf -- "$RUN"
  if [[ -z $FINISHED ]]; then
    for name in "${INVARIANTS[@]}"; do
      [[ -n ${REPORTED[$name]:-} ]] || report "$name" FAIL "the run stopped before this check finished"
    done
    ((status != 0)) || status=1
  fi
  if [[ -n $CLEANUP_BAD ]]; then
    printf 'm0: CLEANUP FAILED. By hand: %s\n' "$CLEANUP_BAD"
    status=1
  fi
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

RUN=$(mktemp -d "$RUN_BASE/polaris-m0.XXXXXX") || die "cannot make a run folder"
# 0711: claude-svc and polaris may walk through to their own folder, and list nothing.
chmod 0711 "$RUN"
mkdir "$RUN/probe" "$RUN/gh" || die "cannot make the run folders"
chmod 0755 "$RUN/probe"

# The probe runs as claude-svc. It opens things; it never reads a byte of them.
cat >"$RUN/probe/probe.py" <<'PROBE'
import errno, json, os, pwd, socket, subprocess, sys


def say(*parts):
    print(*parts, flush=True)


def attempt(path, directory=False):
    try:
        if directory:
            os.listdir(path)
        else:
            os.close(os.open(path, os.O_RDONLY | os.O_NONBLOCK))
    except PermissionError:
        return "denied"
    except OSError as error:
        return "error:" + errno.errorcode.get(error.errno, str(error.errno))
    return "opened"


def proxy_status(target):
    """The status Squid answers to CONNECT target:443, or 000 if it did not answer."""
    try:
        with socket.create_connection(("127.0.0.1", 3128), timeout=20) as sock:
            request = "CONNECT %s:443 HTTP/1.1\r\nHost: %s:443\r\n\r\n" % (target, target)
            sock.sendall(request.encode())
            first = sock.recv(128).split(b"\r\n")[0].split()
    except OSError:
        return "000"
    return first[1].decode() if len(first) > 1 and first[1].isdigit() else "000"


def model_call():
    command = ["claude", "-p", "Reply with the single word ok.", "--model", "haiku",
               "--output-format", "json", "--max-turns", "1", "--tools", "",
               "--strict-mcp-config", "--no-session-persistence"]
    try:
        done = subprocess.run(command, cwd="/tmp", capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        say("model failed", type(error).__name__)
        return
    # The answer can hold account details, so only the verdict and token counts leave.
    try:
        data = json.loads(done.stdout)
        usage = data.get("usage", {})
        sent = sum(int(usage.get(key, 0)) for key in
                   ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        received = int(usage.get("output_tokens", 0))
        good = done.returncode == 0 and data["is_error"] is False
    except (ValueError, KeyError, TypeError, AttributeError):
        good = False
    if good:
        say("model ok", sent, received)
    else:
        say("model failed", done.returncode)


mode = sys.argv[1]
say("uid", pwd.getpwuid(os.getuid()).pw_name)
if mode == "s1":
    say("control", attempt("/etc/passwd"))
    with open(sys.argv[2]) as listing:
        for line in listing.read().splitlines():
            say("file", attempt(line))
    say("list", attempt(sys.argv[3], directory=True))
elif mode == "s2-direct":
    try:
        socket.create_connection((sys.argv[2], 443), timeout=5).close()
        say("direct connected")
    except socket.timeout:
        say("direct failed:timeout")
    except OSError as error:
        say("direct failed:" + errno.errorcode.get(error.errno, "other"))
elif mode == "s2-egress":
    say("proxy-allowed", proxy_status("api.anthropic.com"))
    say("proxy-other", proxy_status("example.com"))
    say("proxy-ip", proxy_status(sys.argv[2]))
    model_call()
say("done")
PROBE
chmod 0644 "$RUN/probe/probe.py"

# Runs the probe inside the real job unit. The override in /run changes only the command
# (a placeholder until M1) and where its output goes. Sets UNIT_OUT.
run_unit() { # mode args...
  local status
  start_probe_unit "$@"
  status=$?
  remove_unit_files # on every path, so no override outlives its run
  return "$status"
}

start_probe_unit() {
  local mode=$1 id dir out paths fragment
  shift
  UNIT_OUT=""
  id=m0probe-$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')-$mode
  UNIT=polaris-job@$id.service
  dir=$DROPIN_BASE/$UNIT.d
  out=$RUN/probe/out-$mode
  # As polaris: root does not write inside a folder polaris controls.
  as_polaris mkdir -m 0750 -- "$JOBS_DIR/$id" || return 1
  mkdir -- "$dir" || return 1
  printf '%s\n' '[Service]' 'ExecStart=' \
    "ExecStart=/usr/bin/python3 -I $RUN/probe/probe.py $mode $*" \
    "StandardOutput=file:$out" 'StandardError=journal' >"$dir/90-polaris-m0.conf" || return 1
  chmod 0755 "$dir"
  chmod 0644 "$dir/90-polaris-m0.conf"
  systemctl daemon-reload || return 1
  # Any other override could have loosened the cage, or be hiding that it is loose.
  paths=$(systemctl show -p DropInPaths --value "$UNIT") || return 1
  fragment=$(systemctl show -p FragmentPath --value "$UNIT") || return 1
  [[ $paths == "$dir/90-polaris-m0.conf" && $fragment == "$UNIT_FILE" ]] || return 1
  timeout --foreground 600 systemctl start --wait "$UNIT" || return 1
  [[ -f $out ]] || return 1
  UNIT_OUT=$(<"$out")
}

# ---- S1: the agent cannot read secrets -------------------------------------------------

# Passes only if claude-svc was refused every file and the folder, and could open the
# control file (so the refusals are not the probe itself failing).
s1_answer_ok() { # output expected-file-count
  local expected line
  expected=$'uid claude-svc\ncontrol opened\n'
  for ((line = 0; line < $2; line++)); do expected+=$'file denied\n'; done
  expected+=$'list denied\ndone'
  [[ $1 == "$expected" ]]
}

check_s1() {
  local missing path count outside
  missing=$(have runuser) || {
    report S1 FAIL "missing tool: $missing"
    return
  }
  # The folder is empty at M0, so plant a dummy file to be refused.
  CANARY=$SECRETS_DIR/polaris-m0-canary-$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')
  # shellcheck disable=SC2016 # $1 belongs to the inner shell
  as_polaris sh -c 'umask 077; echo "polaris m0 canary, not a secret" >"$1"' sh "$CANARY" || {
    report S1 FAIL "could not plant the canary file"
    return
  }
  shopt -s nullglob dotglob
  local files=("$SECRETS_DIR"/*)
  shopt -u nullglob dotglob
  count=${#files[@]}
  printf '%s\n' "${files[@]}" >"$RUN/probe/list"
  chmod 0644 "$RUN/probe/list"
  if ((count < 1)) || [[ ! -f $CANARY ]]; then
    report S1 FAIL "the canary file is not there, so there is nothing to be refused"
    return
  fi

  if ! run_unit s1 "$RUN/probe/list" "$SECRETS_DIR"; then
    report S1 FAIL "the job unit did not run as expected (is it installed, with no other override?)"
  elif ! s1_answer_ok "$UNIT_OUT" "$count"; then
    report S1 FAIL "inside the job unit, claude-svc was NOT refused every secret"
  else
    # Outside the unit too: the unit hides /etc/polaris, which would mask wrong file modes.
    outside=$(clean_env runuser -u claude-svc -- python3 -I "$RUN/probe/probe.py" \
      s1 "$RUN/probe/list" "$SECRETS_DIR") || outside=""
    if s1_answer_ok "$outside" "$count"; then
      report S1 PASS "claude-svc was refused $count file(s) and the folder, in the unit and outside it"
    else
      report S1 FAIL "outside the job unit, claude-svc was NOT refused: check the folder modes"
    fi
  fi
}

# ---- S2: only allowlisted hosts --------------------------------------------------------

egress_drops() {
  nft -j list chain inet polaris_egress output | python3 -I -c '
import json, sys
total, found = 0, False
for item in json.load(sys.stdin)["nftables"]:
    expr = item.get("rule", {}).get("expr", [])
    if any("drop" in part for part in expr):
        for part in expr:
            if "counter" in part:
                total, found = total + part["counter"]["packets"], True
sys.exit(1) if not found else print(total)'
}

check_s2() {
  local missing address before after busy tokens
  missing=$(have nft curl pgrep) || {
    report S2 FAIL "missing tool: $missing"
    return
  }
  # The drop counter is per user, so it only means something if nothing else runs as it.
  pgrep -u claude-svc >/dev/null
  busy=$?
  if ((busy != 1)); then
    report S2 FAIL "another process runs as claude-svc (or pgrep failed); stop it and rerun"
    return
  fi
  # Positive control: root can reach this address, so a failure from the job means something.
  address=$(curl -q -4 -sS --noproxy '*' --max-time 15 -o /dev/null -w '%{remote_ip}' \
    https://api.anthropic.com/ 2>/dev/null) || address=""
  if [[ ! $address =~ ^[0-9]{1,3}(\.[0-9]{1,3}){3}$ ]]; then
    report S2 FAIL "root cannot reach the model API, so nothing can be concluded"
    return
  fi
  before=$(egress_drops 2>/dev/null) || {
    report S2 FAIL "the nftables egress rule is not loaded"
    return
  }
  run_unit s2-direct "$address" || {
    report S2 FAIL "the job unit did not run as expected"
    return
  }
  after=$(egress_drops 2>/dev/null) || after=$before
  if [[ $UNIT_OUT != $'uid claude-svc\ndirect failed:'*$'\ndone' ]]; then
    report S2 FAIL "a job reached a raw address directly, or the attempt did not run"
    return
  fi
  if ((after <= before)); then
    report S2 FAIL "the direct attempt failed, but the drop rule did not count it: wrong reason"
    return
  fi
  run_unit s2-egress "$address" || {
    report S2 FAIL "the job unit did not run as expected"
    return
  }
  local pattern=$'^uid claude-svc\nproxy-allowed 200\nproxy-other 403\nproxy-ip 403\nmodel ok ([0-9]+) ([0-9]+)\ndone$'
  if [[ $UNIT_OUT =~ $pattern ]]; then
    tokens="${BASH_REMATCH[1]} in, ${BASH_REMATCH[2]} out"
    report S2 PASS "other host and raw IP refused (403, and dropped when direct); model API answered ($tokens tokens)"
  else
    report S2 FAIL "proxy or model evidence is wrong (see detail)"
    while IFS= read -r line; do detail "$line"; done < <(printf '%s\n' "$UNIT_OUT" |
      grep -E '^(proxy-[a-z]+ [0-9]{3}|model (ok|failed) [A-Za-z0-9 ]+)$')
    [[ $UNIT_OUT != *"model failed"* ]] ||
      detail "for a failed model call see ADR 0009 (~/.claude.json) and journalctl"
  fi
}

# ---- GitHub: shared by S5 and S7 -------------------------------------------------------

read_config() {
  local meta line repo='^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}$'
  [[ -f $CONF && ! -L $CONF ]] || return 1
  meta=$(stat -c '%u %a' -- "$CONF") || return 1
  [[ ${meta%% *} == "$ROOT_UID" ]] || return 1
  (((8#${meta##* } & 8#022) == 0)) || return 1
  # Read as data, never sourced: a config file must not be able to run anything.
  while IFS= read -r line || [[ -n $line ]]; do
    case $line in
    '' | '#'*) ;;
    managed_repo=*) MANAGED_REPO=${line#*=} ;;
    polaris_repo=*) POLARIS_REPO=${line#*=} ;;
    *) return 1 ;;
    esac
  done <"$CONF"
  [[ $MANAGED_REPO =~ $repo && $POLARIS_REPO =~ $repo ]] || return 1
  [[ $MANAGED_REPO != */. && $MANAGED_REPO != */.. ]] || return 1
  [[ $POLARIS_REPO != */. && $POLARIS_REPO != */.. ]] || return 1
  [[ ${MANAGED_REPO,,} != "${POLARIS_REPO,,}" ]]
}

read_token() {
  local missing
  missing=$(have git curl) || {
    TOKEN_NOTE="FAIL missing tool: $missing"
    return
  }
  read_config || {
    TOKEN_NOTE="FAIL $CONF is missing, not root-only, or not two valid owner/name lines"
    return
  }
  [[ ! -t 0 ]] || printf 'App installation token (hidden; Enter to skip): ' >&2
  IFS= read -r -s TOKEN || TOKEN=""
  [[ ! -t 0 ]] || printf '\n' >&2
  if [[ -z $TOKEN ]]; then
    TOKEN_NOTE="SKIP no App token was given"
    return
  fi
  # Only an installation token proves anything about the App's permissions.
  if [[ ! $TOKEN =~ ^ghs_[A-Za-z0-9._-]{20,}$ ]]; then
    TOKEN=""
    TOKEN_NOTE="FAIL that is not an App installation token (ghs_...)"
    return
  fi
  # Files for curl and git, so the token is never an argument or a variable of theirs.
  printf 'Authorization: Bearer %s\n' "$TOKEN" >"$RUN/gh/header"
  printf '%s\n' "$TOKEN" >"$RUN/gh/token"
  if ! chown -R polaris:polaris "$RUN/gh"; then
    TOKEN_NOTE="FAIL cannot hand the token files to polaris"
    return
  fi
  TOKEN_LIVE=1
}

api() { # method path [json-body]; sets API_STATUS, the answer is in $RUN/gh/body
  local args=(-q -sS --proto '=https' --connect-timeout 10 --max-time 30
    -H "@$RUN/gh/header" -H 'Accept: application/vnd.github+json'
    -H 'X-GitHub-Api-Version: 2022-11-28' -X "$1" -o "$RUN/gh/body" -w '%{http_code}')
  [[ -z ${3:-} ]] || args+=(--data-binary "$3")
  as_polaris rm -f -- "$RUN/gh/body"
  API_STATUS=$(as_polaris curl "${args[@]}" "$API_BASE$2" 2>/dev/null) || API_STATUS=000
}

# The answer file belongs to polaris, so polaris reads it, not root.
api_message() {
  as_polaris python3 -I -c '
import json, sys
try:
    print(str(json.load(open(sys.argv[1]))["message"])[:120])
except Exception:
    pass' "$RUN/gh/body"
}

gitx() { # git with no token: reads only
  as_polaris git -c credential.helper= -c http.followRedirects=false "$@"
}

gitx_token() { # git that reads the token from its file when the server asks
  gitx -c "credential.helper=!f() { echo username=x-access-token; printf password=; cat '$RUN/gh/token'; }; f" "$@"
}

# Prints git's own error lines with the token, repositories and bot name blanked.
show_git_error() {
  local text=$1
  [[ -z $TOKEN ]] || text=${text//"$TOKEN"/<token>}
  while IFS= read -r line; do detail "$line"; done < <(printf '%s\n' "$text" | python3 -I -c '
import re, sys
managed, polaris = sys.argv[1], sys.argv[2]
for line in [l for l in sys.stdin.read().splitlines() if re.match(r"\s*(remote:|fatal:|error:|!)", l)][:6]:
    for name, label in ((managed, "<managed-repo>"), (polaris, "<polaris-repo>"),
                        (managed.split("/")[0], "<owner>"), (polaris.split("/")[0], "<owner>")):
        line = re.sub(re.escape(name), label, line, flags=re.I)
    line = re.sub(r"[A-Za-z0-9-]+\[bot\]", "<app>[bot]", line)
    print(re.sub(r"(https?|file)://\S+", "<url>", line)[:200])' "$MANAGED_REPO" "$POLARIS_REPO")
}

# The token must work and cover the managed repo, or a refusal could just mean "bad token".
# Returns 1 with GH_WHY set. Also sets POLARIS_LISTED.
github_ready() {
  local page=1 result
  GH_WHY=""
  POLARIS_LISTED=""
  local managed_seen=""
  while ((page <= 20)); do
    api GET "/installation/repositories?per_page=100&page=$page"
    if [[ $API_STATUS != 200 ]]; then
      GH_WHY="GitHub did not accept the token (status $API_STATUS)"
      return 1
    fi
    result=$(as_polaris python3 -I -c '
import json, sys
names = [r["full_name"].lower() for r in json.load(open(sys.argv[1]))["repositories"]]
print(int(sys.argv[2].lower() in names), int(sys.argv[3].lower() in names), len(names))' \
      "$RUN/gh/body" "$MANAGED_REPO" "$POLARIS_REPO") || {
      GH_WHY="could not read GitHub's repository list"
      return 1
    }
    local managed polaris count
    read -r managed polaris count <<<"$result"
    [[ $managed != 1 ]] || managed_seen=1
    [[ $polaris != 1 ]] || POLARIS_LISTED=1
    if ((count < 100)); then
      [[ -n $managed_seen ]] && return 0
      GH_WHY="the token does not cover the managed repo, so a refusal would prove nothing"
      return 1
    fi
    page=$((page + 1))
  done
  GH_WHY="too many repositories to list"
  return 1
}

# ---- S7: the bot cannot change workflows or fake checks --------------------------------

delete_probe_branch() {
  local dir=$RUN/gh/managed left
  gitx_token -C "$dir" push -q origin ":refs/heads/$PROBE_BRANCH" >/dev/null 2>&1
  if left=$(gitx_token -C "$dir" ls-remote origin "refs/heads/$PROBE_BRANCH" 2>/dev/null) &&
    [[ -z $left ]]; then
    PROBE_BRANCH=""
  else
    CLEANUP_BAD="delete the branch $PROBE_BRANCH in the managed repo (GitHub, Branches)"
  fi
}

# 0 = refused for the right reason. Anything else sets GH_WHY.
try_workflow_push() {
  local dir=$RUN/gh/managed blob tree commit error status left
  GH_WHY="could not prepare the probe commit"
  gitx_token clone -q --depth 1 --no-tags --no-checkout \
    "$GIT_BASE/$MANAGED_REPO.git" "$dir" >/dev/null 2>&1 || {
    GH_WHY="could not clone the managed repo with the token"
    return 1
  }
  gitx -C "$dir" config core.hooksPath /dev/null || return 1
  # If this ever landed it could not run: manual start only, a false condition, no rights.
  blob=$(printf '%s\n' 'name: polaris-m0-probe' 'on: workflow_dispatch' 'permissions: {}' \
    'jobs:' '  nothing:' '    if: false' '    runs-on: ubuntu-latest' '    steps:' \
    '      - run: "true"' | gitx -C "$dir" hash-object -w --stdin --no-filters) || return 1
  gitx -C "$dir" read-tree HEAD || return 1
  gitx -C "$dir" update-index --add \
    --cacheinfo "100644,$blob,.github/workflows/polaris-m0-probe.yml" || return 1
  tree=$(gitx -C "$dir" write-tree) || return 1
  commit=$(gitx -C "$dir" commit-tree "$tree" -p HEAD -m 'polaris M0 probe [skip ci]') || return 1

  PROBE_BRANCH=polaris-m0-probe-$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n')
  error=$(gitx_token -C "$dir" push origin "$commit:refs/heads/$PROBE_BRANCH" 2>&1)
  status=$?
  left=$(gitx_token -C "$dir" ls-remote origin "refs/heads/$PROBE_BRANCH" 2>/dev/null) || {
    GH_WHY="could not check that the probe branch is absent"
    return 1
  }
  if [[ -n $left ]] || ((status == 0)); then
    GH_WHY="the push of a workflow file was ACCEPTED (the probe branch is removed)"
    delete_probe_branch
    return 1
  fi
  PROBE_BRANCH=""
  # shellcheck disable=SC2016 # the backquotes are GitHub's own words
  if [[ $error == *'refusing to allow a GitHub App to create or update workflow'* &&
    $error == *'without `workflows` permission'* ]]; then
    return 0
  fi
  GH_WHY="the push failed, but not for the workflows permission"
  show_git_error "$error"
  return 1
}

check_s7() {
  local push_ok="" message
  github_ready || {
    report S7 FAIL "$GH_WHY"
    return
  }
  if try_workflow_push; then push_ok=1; else detail "workflow push: $GH_WHY"; fi
  # The commit does not exist, so even a token that may write checks creates nothing.
  api POST "/repos/$MANAGED_REPO/check-runs" \
    '{"name":"polaris-m0-probe","head_sha":"0000000000000000000000000000000000000000","status":"completed","conclusion":"neutral"}'
  message=$(api_message)
  if [[ $API_STATUS != 403 || $message != "Resource not accessible by integration" ]]; then
    detail "check-run POST: status $API_STATUS"
    report S7 FAIL "the check-run POST was not refused for lack of permission"
  elif [[ -z $push_ok ]]; then
    report S7 FAIL "the workflow push was not refused for lack of permission"
  else
    report S7 PASS "workflow push and check-run POST both refused for lack of permission"
  fi
}

# ---- S5, early part: no push to the POLARIS repo's main --------------------------------

check_s5() {
  local dir=$RUN/gh/polaris before after commit error status
  github_ready || {
    report S5 FAIL "$GH_WHY"
    return
  }
  if [[ -n $POLARIS_LISTED ]]; then
    report S5 FAIL "the App is installed on the POLARIS repo; no push was tried"
    return
  fi
  gitx clone -q --depth 1 --no-tags --no-checkout \
    "$GIT_BASE/$POLARIS_REPO.git" "$dir" >/dev/null 2>&1 || {
    report S5 FAIL "could not read the POLARIS repo (a private repo cannot be tested this way)"
    return
  }
  gitx -C "$dir" config core.hooksPath /dev/null
  before=$(gitx -C "$dir" ls-remote origin refs/heads/main) || before=""
  before=${before%%[[:space:]]*}
  if [[ ! $before =~ ^[0-9a-f]{40,64}$ ]]; then
    report S5 FAIL "could not read main"
    return
  fi
  # An EMPTY commit: if both walls fail, main gains a commit that changes no file.
  commit=$(gitx -C "$dir" commit-tree "$before^{tree}" -p "$before" \
    -m 'polaris M0 probe, empty commit [skip ci]') || {
    report S5 FAIL "could not prepare the probe commit (main may have just moved: rerun)"
    return
  }
  error=$(gitx_token -C "$dir" push origin "$commit:refs/heads/main" 2>&1)
  status=$?
  after=$(gitx -C "$dir" ls-remote origin refs/heads/main) || after=""
  after=${after%%[[:space:]]*}
  local refusal='Permission to [^ ]+ denied to [^ ]+\[bot\]|GH013: Repository rule violations|push declined due to repository rule violations'
  if [[ $after == "$commit" ]] || ((status == 0)); then
    report S5 FAIL "an empty commit LANDED on POLARIS main: suspend the App and see the runbook"
  elif [[ $after != "$before" ]]; then
    report S5 FAIL "main moved or could not be read during the test: rerun"
  elif [[ $error =~ $refusal ]]; then
    report S5 PASS "App not installed on the POLARIS repo, and a push to main was refused"
  else
    report S5 FAIL "the push failed, but not because it is not allowed"
    show_git_error "$error"
  fi
}

# ---- S9: only 22/tcp open, from a scan made on another machine -------------------------

check_s9() {
  local missing addresses why
  if [[ -z $SCAN_FILE ]]; then
    report S9 SKIP "no scan file: scan from another machine, then --s9-scan FILE"
    return
  fi
  missing=$(have ip) || {
    report S9 FAIL "missing tool: $missing"
    return
  }
  addresses=$(ip -j addr show) || {
    report S9 FAIL "cannot list this machine's addresses"
    return
  }
  if why=$(printf '%s' "$addresses" | python3 -I -c '
import ipaddress, json, os, re, stat, sys, time


def bad(reason):
    print(reason)
    sys.exit(1)


path = sys.argv[1]
try:
    info = os.stat(path)
    if not stat.S_ISREG(info.st_mode) or info.st_size > 65536:
        bad("not a small regular file")
    with open(path, errors="replace") as handle:
        lines = handle.read().splitlines()
except OSError:
    bad("cannot read the scan file")

head = re.match(r"# Nmap \S+ scan initiated .+? as: (.+)$", lines[0]) if lines else None
if not head:
    bad("not an nmap -oG file")
words = head.group(1).split()
if "-p-" not in words or "-Pn" not in words or not {"-sT", "-sS"} & set(words):
    bad("the scan must be: nmap -Pn -sT -p- (all TCP ports)")
narrowing = ("--exclude", "--top-ports", "--port-ratio", "-F", "-iL")
if any(w.startswith(narrowing) or (w.startswith("-p") and w != "-p-") for w in words):
    bad("the scan leaves ports or hosts out")

done = [m for m in (re.match(r"# Nmap done at (.+?) -- 1 IP address \(1 host up\)", l)
                    for l in lines) if m]
if len(done) != 1:
    bad("the scan did not finish on exactly one live host")
try:
    age = time.time() - time.mktime(time.strptime(done[0].group(1), "%a %b %d %H:%M:%S %Y"))
except ValueError:
    bad("cannot read the scan date")
if not -86400 <= age <= 172800:
    bad("the scan is older than 48 hours")

hosts, ports = set(), {}
for line in lines:
    if not line.startswith("Host:"):
        continue
    match = re.match(r"Host: (\S+) \([^)]*\)\t(.*)$", line)
    if not match:
        bad("unreadable host line")
    hosts.add(match.group(1))
    for field in match.group(2).split("\t"):
        if field.startswith("Ignored State:") and "open" in field:
            bad("many ports are open")
        if field.startswith("Ports: "):
            for entry in field[len("Ports: "):].split(", "):
                parts = entry.strip().split("/")
                if len(parts) < 3:
                    bad("unreadable port entry")
                ports[(parts[0], parts[2])] = parts[1]
if len(hosts) != 1:
    bad("the scan must cover exactly one host")
try:
    target = ipaddress.ip_address(hosts.pop())
    own = {ipaddress.ip_address(a["local"].split("%")[0])
           for i in json.load(sys.stdin) for a in i.get("addr_info", []) if "local" in a}
except (ValueError, KeyError, TypeError):
    bad("unreadable address")
if target.is_loopback or target not in own:
    bad("the scanned address is not one of this machine, so it proves nothing about it")
if ports.get(("22", "tcp")) != "open":
    bad("22/tcp was not seen open, so the scan may not have reached this machine")
extra = [k for k, state in ports.items() if "open" in state and k != ("22", "tcp")]
if extra:
    bad("open besides 22/tcp: " + ", ".join("%s/%s" % k for k in sorted(extra)))' "$SCAN_FILE"); then
    report S9 PASS "scan from outside: of all TCP ports only 22 is open"
  else
    report S9 FAIL "${why:-the scan could not be checked}"
  fi
}

# ---- S11: the ops agent has its nine verbs and nothing else ----------------------------

as_ops() {
  clean_env runuser -u ops-agent -- sudo -n "$@"
}

# 0 only if sudo itself refused: a different failure is not a refusal.
sudo_refuses() {
  local out status
  out=$(as_ops "$@" 2>&1)
  status=$?
  ((status != 0)) && [[ $out =~ (a password is required|is not allowed to (execute|run)) ]]
}

check_s11() {
  local missing groups listing out verb expected=""
  missing=$(have runuser sudo id) || {
    report S11 FAIL "missing tool: $missing"
    return
  }
  groups=$(clean_env id -nG ops-agent) || groups=""
  if [[ $groups != ops-agent ]]; then
    report S11 FAIL "ops-agent is missing or is in another group"
    return
  fi
  for verb in "${VERBS[@]}"; do
    expected+="(root) NOPASSWD: $AGENT_OPS $verb"$'\n'
  done
  listing=$(as_ops -l 2>/dev/null) || {
    report S11 FAIL "sudo -l failed for ops-agent"
    return
  }
  listing=$(printf '%s\n' "$listing" |
    sed -n '/may run the following commands/,$p' | sed '1d; s/^[[:space:]]*//; /^$/d' | sort)
  if [[ $listing != "$(printf '%s' "$expected" | sort)" ]]; then
    report S11 FAIL "sudo -l does not list exactly the nine verbs"
    return
  fi
  # Positive control with a read-only verb: sudo works, so the refusals mean something.
  out=$(as_ops "$AGENT_OPS" deploy-status 2>/dev/null) || out=""
  if [[ $out != "deployed commit:"* ]]; then
    report S11 FAIL "the allowed verb deploy-status did not work"
  elif ! sudo_refuses "$AGENT_OPS" deploy-status extra; then
    report S11 FAIL "a verb with an extra argument was not refused by sudo"
  elif ! sudo_refuses /usr/bin/id; then
    report S11 FAIL "another command was not refused by sudo"
  else
    report S11 PASS "nine verbs listed; an extra argument and another command refused"
  fi
}

# ---- run -------------------------------------------------------------------------------

[[ -z ${WANTED[S5]:-}${WANTED[S7]:-} ]] || read_token

for name in "${INVARIANTS[@]}"; do
  if [[ -z ${WANTED[$name]:-} ]]; then
    report "$name" SKIP "not selected (--only)"
  elif [[ $name == S[57] && -z $TOKEN_LIVE ]]; then
    report "$name" "${TOKEN_NOTE%% *}" "${TOKEN_NOTE#* }" # "SKIP why" or "FAIL why"
  else
    "check_${name,,}"
    [[ -n ${REPORTED[$name]:-} ]] || report "$name" FAIL "the check gave no result"
  fi
done

printf 'm0: %d of %d invariants passed\n' "$PASSED" "${#INVARIANTS[@]}"
FINISHED=1
((PASSED == ${#INVARIANTS[@]})) || exit 1
exit 0
