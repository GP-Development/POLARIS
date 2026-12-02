---
doc_id: roadmap
title: "POLARIS build roadmap"
status: authoritative
owns: The reference build plan: stages, steps and exit tests (frozen; progress lives in docs/todo)
update_when: The plan itself changes, or it is reconciled with the private plan
depends_on: []
---

# POLARIS — Build roadmap (v1)

> **Reference only.** Progress is tracked in `docs/todo/` (see `docs/todo/README.md`),
> not here. The boxes below are frozen: do not tick them. Each TODO points at a section
> of this plan with its `roadmap` key, and the check fails if that heading is renamed or
> removed, so keep the headings stable. ADR 0008 records the change.

Last reconciled with private plan: 2026-12-02

**Checkbox rule.** A ticked box (`- [x]`) must end with evidence, checked by
`scripts/check_roadmap.py` in the pre-commit hook and in CI:

- `(test: tests/invariants/test_example.py::test_name)` — a test that exists under
  `tests/`. The `::name` part is optional.
- `(human: what you personally checked)` — for things only the owner can verify
  (credentials, "one traced task explained back"). Only the owner adds this marker;
  Claude Code never ticks a box with it.

The date above is refreshed by the owner each time the roadmap is compared with the
private plan. After 30 days the check warns; a missing or future date fails it.

This is the generic, repo-safe version of the implementation plan. It names no real
project, host, account or budget figure (invariant S12). Instance-specific values
(hostnames, repo names, IDs, runner providers, spending limits) live in the private
plan and in `/etc/polaris/config.toml` on the host.

POLARIS is built in ten gated stages: P, then M0 to M7. Each stage ends with an exit
test you run and one real task you trace with `polaris trace` and explain back without
notes. The next stage does not start until both pass. The core value — describe work
from your phone, get back a verified PR — arrives at M3.

```text
P ─▶ M0 ─▶ M1 ─▶ M2 ─▶ M3 ─▶ M3b ─▶ M4 ─▶ M5 ─▶ M6 ─▶ M7
prep  harden  one job  loop  phone  PM     CI+review shadow auto  planning
                                                          merge
```

Names used below: **the host** (the single VM POLARIS runs on), **admin** (the human's
sudo account), **managed project** (a repo POLARIS works on), **the owner** (the human).

---

## Build approach

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12, `mypy --strict` | Strict typing catches state-machine mistakes early |
| Dependencies | uv; lockfile exported with hashes; installs use `pip --require-hashes` | Hash-checked installs at deploy |
| Database | psycopg 3, raw SQL in numbered `migrations/*.sql`, no ORM | The SQL reviewed is the SQL that runs |
| Schemas | pydantic v2 for config, job files, PM and reviewer JSON | One validator for every model output |
| HTTP | httpx with explicit timeouts; GitHub App JWT via PyJWT | Few dependencies, one wrapper per service |
| CLI | typer: `polaris run`, `trace`, `why`, `migrate`, `reconcile` | One entry point for the owner, systemd and tests |
| Tests | pytest; throwaway PostgreSQL; fakes for GitHub, Telegram, OpenRouter, systemd | The reconciler is tested against recorded reality |
| Lint and scans | ruff, mypy, gitleaks, pip-audit, pre-commit identity hook | S12 enforced before anything is committed |

### Repository layout

```text
polaris/
  core/        reconciler, state machines, timeouts, leases
  executor/    Executor interface + local systemd executor, job runner
  verify/      collect-time checks (bundle, scope, secrets, identity, size)
  github/      App auth, publish, merge function
  ci/          CI provider adapter interface + GitHub Actions adapter
  telegram/    long poller, commands, approval cards
  ai/          model client wrapper, PM, dispatch, reviewer, triage, researcher
  db/          queries, lease, side_effects helpers
  deploy/      self-deploy script and health check
migrations/    0001_init.sql ...
deploy/system/ systemd units, polkit rule, sudoers, proxy allowlist, agent-ops (privileged)
config.example.toml
docs/          plan, architecture, security, ADRs, runbook
tests/         unit, integration, invariants (fictional fixtures only)
```

---

## Stage P — Prepare (no code)

Every credential exists, is stored in the owner's password manager and has the
narrowest scope before M0 starts.

- [ ] Snapshot the clean host boot volume as the rollback point before hardening.
- [ ] Confirm the host runs cgroup v2 (`stat -fc %T /sys/fs/cgroup` prints `cgroup2fs`).
- [ ] Create the GitHub App: Contents RW, Pull requests RW, Checks/Actions R, Metadata R, Variables W; Workflows, Checks-write, Statuses-write, Administration all **None**. Install on managed repos only. Private key goes straight into the password manager.
- [ ] Create a read-only deploy key for the POLARIS repo (used from M2).
- [ ] Create the Telegram bot; record the owner's numeric user ID (instance config only); disable group joins.
- [ ] Create one OpenRouter key per role (reviewer, triage, PM, research), each with a hard credit limit from the instance budget.
- [ ] Create an object-storage bucket for backups with a lifecycle rule (14 daily, 8 weekly) and a policy that lets the host only create objects (no read, no delete).
- [ ] Generate an `age` keypair off the host; only the public key goes on the host.
- [ ] Turn on passkey or hardware-key sign-in for the owner's GitHub account.
- [ ] Set the GitHub account's Actions spending limit to $0.
- [ ] Create the local denylist at `~/.config/polaris/denylist.txt` (outside the repo) and run `git config core.hooksPath scripts/hooks`.

**Security note:** each secret has exactly one home on the host
(`/etc/polaris/secrets/`, 0600, owner `polaris`) and one off it (password manager).
Nothing is pasted into chat, shell history or environment variables.

---

## M0 — Hardening

Build the cage before anything lives in it. Every item is applied by the owner as
admin; Claude Code only writes the files into `deploy/system/`.

### Host and users

- [ ] SSH key-only for admin; `PasswordAuthentication no`, `PermitRootLogin no`; host firewall and cloud security list allow inbound 22 only.
- [ ] System updates by hand, between tasks: all updates, no automatic reboot, the `dnf-automatic` timers masked (ADR 0004); Claude Code pinned and updated by the owner. Automatic updates that run only while no job is active are a required follow-up, built once the reconciler can report idle (M2; ADR 0004).
- [ ] Users: `polaris`, `claude-svc` (nologin), `ops-agent`, `polaris-proxy` (nologin); groups `polaris-read` (mirror readers) and `polaris-job` (holds `claude-svc`, reads `in/`).
- [ ] Folders: `/srv/polaris/mirrors` (polaris rw, polaris-read r), `/srv/polaris/jobs`, `/var/log/polaris`, `/etc/polaris/secrets` (0700 dir, 0600 files, owner polaris).
- [ ] PostgreSQL 16 on the Unix socket only; peer auth maps `polaris` to role `polaris_rw`.

### Egress proxy and job unit

- [ ] Squid as `polaris-proxy` on 127.0.0.1:3128: CONNECT to port 443 only; `dstdomain` allowlist = `api.anthropic.com`, `claude.ai`, `platform.claude.com`; everything else denied and logged.
- [ ] nftables owner match drops every outbound packet from the `claude-svc` UID except to localhost (its `claude setup-token` login also goes through the proxy).
- [ ] `polaris-job@.service`: `User=claude-svc`, `IPAddressDeny=any`, `IPAddressAllow=localhost`, `HTTPS_PROXY=http://127.0.0.1:3128`, `MemoryMax=1.5G`, `RuntimeMaxSec=3600`, `NoNewPrivileges=yes`, `PrivateTmp=yes`, `ProtectSystem=strict`, `ReadWritePaths` = that job's folder and `~/.claude` only, `InaccessiblePaths=/etc/polaris`, empty capability set.
- [ ] polkit rule: `polaris` may start/stop only `polaris-job@*.service` (from M2, also restart `polaris.service`). Check the SELinux context of the rules file.
- [ ] Log in once as `claude-svc` with `claude setup-token`.

### GitHub and repo controls (in each managed repo)

- [ ] `CODEOWNERS` covering `.github/`, `tests/acceptance/`, benchmark paths, `CLAUDE.md`, `docs/polaris/` (advisory on GitHub Free).
- [ ] `policy.yml` with its rules inline: protected paths, acceptance-test edits, dependency manifest changes, risky SQL in migrations; plus `gitleaks` with a custom `sk-ant-` rule.
- [ ] `merge_mode` recorded per repo in instance config (`api` on GitHub Free, `github-auto-merge` on Pro).

### Ops agent

- [ ] `/usr/local/lib/agent-ops/agent-ops`, root-owned in a root-owned folder: a `case` over the nine verbs; no argument reaches a shell.
- [ ] Sudoers: nine explicit lines, one per verb with its exact argument, for `ops-agent`.
- [ ] Snippet-message format (what, why, commands, undo) in `docs/ops-agent.md`.

### Exit test

`tests/invariants/m0.sh`, run as admin, switching into each user:

| Invariant | Check | Expected |
| --- | --- | --- |
| S1 | As `claude-svc` in a job unit: read `/etc/polaris/secrets/*` | Permission denied |
| S2 | From a job unit: a non-allowlisted host and a raw IP | Both fail; the model API succeeds |
| S7 | With an App token: push to `.github/workflows/`; POST a check run | Both refused |
| S9 | External port scan from another network | Only 22/tcp open |
| S11 | As `ops-agent`: `sudo -l`; a verb with extra arguments | Nine verbs listed; extras refused |

---

## M1 — One job, by hand

`polaris run TASK-1` runs prepare, launch, collect, verify, push and open-PR once.
The owner merges the PR.

### Build order

1. **Schema `0001_init.sql`** — projects, repos, tasks, jobs, events, side_effects, commands, approvals, proposals, reviews, quota_windows, usage, leases, deployments, schema_migrations. Roles: `polaris_rw`, `polaris_migrator` (DDL only), `agent_ro` (SELECT on `status` views, INSERT on proposals). `polaris migrate` refuses edited migrations by checksum.
2. **Config** — pydantic model loaded from `/etc/polaris/config.toml`; secrets read from files, never env vars; unknown keys rejected.
3. **Mirror manager** — bare mirror per repo, fetched with a one-hour installation token passed in memory only. Mirror config: `core.hooksPath=/dev/null`, `transfer.fsckObjects=true`.
4. **Executor interface** — `prepare / launch / status / collect / cancel`; the local executor writes `in/` files atomically and launches `polaris-job@JOB`.
5. **Job runner** (as `claude-svc`) — validate job ID; `git clone --shared`; check out `base_sha`; run `claude -p` with `--json-schema`, `--max-turns`, `--permission-mode dontAsk`, `--settings in/settings.json`, `--no-session-persistence`; stream transcript; bundle `base_sha..HEAD`; write `result.json`; rename `DONE` last.
6. **Collect and verify** — read `out/` as plain files only; all git runs in the mirror: `git bundle verify`, fetch into `refs/polaris/JOB`, then the eight checks (integrity, claim match, scope, protected paths, gitleaks on the range, size, schema, identity).
7. **Publish** — refuses without a verification record (S4); pushes `polaris/TASK`, opens the PR as the App; every call is a `side_effects` row, intended then confirmed.
8. **`polaris trace TASK-n`** — every state change, owner, file and record for a task.
9. **Restart recovery** — RUNNING with active unit → watch; unit gone and `DONE` present → collect; else FAILED `orchestrator-restart`. Unconfirmed side effects are checked against GitHub before any retry.

### Exit test

- [ ] A real task becomes a verified PR, and the owner merges it.
- [ ] S3: planted hook never runs. S4: planted `sk-ant-` string rejected before push. S12: planted project name and email rejected; local commit blocked by the hook.
- [ ] Killing `polaris` during RUNNING recovers cleanly, with no duplicate push or PR.
- [ ] One traced task explained back without notes.

---

## M2 — Reconciler and self-deploy

A 30-second level-triggered loop replaces the owner as driver.

1. **Transition table as data** — every state's owner, max dwell and timeout action; a test fails if a non-terminal state lacks an exit (except AWAITING_APPROVAL).
2. **`reconcile_once()`** — pure: facts in, intended actions out; side effects executed separately.
3. **Loop and lease** — `polaris.service`; a `leases` row with a 30 s heartbeat makes a second instance exit.
4. **Commands inbox** — CLI verbs insert into `commands`; only the reconciler consumes them.
5. **Quota parking** — detect the subscription limit; QUOTA_PARKED with a reset estimate; three parks in a row → NEEDS_HUMAN; parks never consume repair attempts.
6. **Watchdog** — kill a RUNNING unit after 10 min with no transcript growth; 10 GB free-disk guard before launch.
7. **`polaris why TASK-n`** — state, since, owner, waiting on, next check, deadline, last three events; also "why is nothing running?".
8. **Self-deploy** — timer every 5 min as `polaris`: fetch with the read-only deploy key; verify fast-forward, merged PR approved by the owner (or merged by the owner via bypass), checks green, signature verified; hold on `deploy/system/` changes; wait for idle; release dir, hash-checked install, pre-deploy `pg_dump`; `polaris migrate` as `polaris_migrator`; symlink switch; heartbeat health check; automatic rollback and mark-bad.
9. **Startup guard** — refuse to start if the schema version is outside the code's range.
10. **Nightly backup** — `pg_dump | age` plus the instance config, uploaded to object storage; restore drill on a fresh VM.

### Exit test

- [ ] Fault injection kills `polaris.service` in every task and job state; every task resumes or lands in NEEDS_HUMAN with a reason; no duplicated side effect.
- [ ] A test release with a migration deploys itself after merge; a broken health check rolls back and is marked bad.
- [ ] A release touching `deploy/system/` is held until `deploy-continue`.
- [ ] Restore drill passes.
- [ ] Multi-repo check: a fictional second repo with its own merge mode; its tasks are selected while the first repo has an open PR (queue blocking is per repo).
- [ ] One traced task explained back.

---

## M3 — Telegram

1. **Long poller** — `getUpdates` with the offset in the DB; drop and log any update not from the owner's numeric ID (S8). No webhook.
2. **Commands** — `/status`, `/why`, `/tasks`, `/propose`, `/prioritize`, `/pause`, `/resume`, `/stop`, `/emergency-stop`, `/quota`, `/hold-deploy`, `/resume-deploy`, `/deploy-continue`; each becomes a `commands` row.
3. **Approval cards** — 32 random bytes per token, only its SHA-256 stored with task, action, head SHA, 24 h expiry; accepted once, only if the PR head still matches.
4. **Free text** — cheapest model classifies; a command is echoed back for a confirm tap before it is queued.
5. **Notifications** — approval needed, NEEDS_HUMAN, merged, post-merge failure, long quota park, daily digest.
6. **Kill switches** — neither path calls a model.

**Exit test:** S8 and S10 pass; a full task run from the phone.

## M3b — PM layer

1. **Planning pass** — on demand, nightly, or when the queue is starved for 6 h; pydantic-validated JSON; one retry, then NEEDS_HUMAN with the raw output.
2. **Model client wrapper** — call class → model, key and data policy (`data_collection: deny`, zero retention where required); errors instead of falling back.
3. **NEEDS_HUMAN classes** — every reason code mapped to standing rule, PM authority list or always-owner; a startup check rejects unmapped codes; the ops agent is in none.
4. **Nightly review** — digest, doc-update PRs, proposals with approval cards.
5. **PM tools write only `commands` rows.**

### Dispatch and paused jobs

- [ ] **Dispatch session** — short, read-only Claude Code run (Sonnet, `--max-turns` capped) that turns an approved task into a repo-aware job spec; holds the job lock; counts toward quota parking.
- [ ] **Mismatch reports** — when a task does not fit the repo, Dispatch reports to the PM instead.
- [ ] **NEEDS_INPUT** — Execution stops with `status: needs_input`; Dispatch answers or escalates to the PM, the PM to the owner; each hop has a dwell timeout.
- [ ] **Resume jobs** — a fresh job carrying the question, the answer and the earlier `result.json`; counts toward the job budget.
- [ ] **PM decision records** — the PM may approve ADRs on its authority list; the policy engine decides which side of the always-owner line a change falls on; every approval logged, sent to Telegram and reversible.

**Exit test:** nightly digest with a proposal approved from the phone; an empty queue starts a planning pass within 6 h; malformed PM output lands in NEEDS_HUMAN; a `needs_input` stop finishes via a resume job; a PM-approved ADR is reversed once.

---

## M4 — CI, review, repair

1. **CI adapter** — `required_checks`, `status(pr, sha)`, `log_excerpt`, `cancel`, `usage`, `health`; matched by head SHA only.
2. **Managed-repo workflows** — `policy.yml` on the trusted tier; `ci.yml` on `${{ vars.LINUX_RUNNER }}`; `export.yml` on merge and nightly. All: `contents: read`, actions pinned by SHA, cancel superseded runs, no secrets.
3. **Runner variables** — `LINUX_RUNNER`, `WINDOWS_RUNNER`; the reconciler flips Windows at a configured share of included minutes and back monthly, writing only allowlisted labels.
4. **Release hardening** — tag must be an ancestor of `main`; strict tag pattern; only the publish job holds `contents: write`.
5. **Failure classification** — `code`, `test-flake`, `infra`, `config`, `unknown`; only `code` triggers repair; infra never consumes attempts.
6. **Repair jobs** — excerpt and findings marked untrusted; two per failure cycle.
7. **Reviewer** — non-Claude model; spec, criteria and diff only; JSON findings as one PR comment; critical/high blocks auto-merge.
8. **Claimed vs actual** — `tests_run` vs what CI ran; mismatch blocks auto-merge.
9. **Reviewer bake-off** — real diffs through 2–3 candidates; primary and fallback recorded in config.
10. **Deny test** — one research request with `data_collection: deny`; sets the research data class.
11. **Budget ladder** — usage fed from OpenRouter; step-downs from the spec; the reviewer never downgrades.

### Managed-project CI policy

- [ ] Windows jobs run only after merge and nightly, never on PR pushes.
- [ ] Optional per project: cross-compile Windows builds on Linux; a real Windows runner only for tests that must run there.
- [ ] Cache toolchains, dependency registries and build outputs keyed on the lockfile.
- [ ] Per PR: headless tests, lint, format check, dependency and secret scans, compile-only check of GPU/windowed features. Nightly: long ignored tests and CPU benchmarks.

**Exit test:** a broken task is repaired or escalated within two attempts; a simulated runner outage consumes no attempt; a reviewer outage turns auto-merge off rather than downgrading.

---

## M5 — Shadow mode (2 weeks)

- [ ] Single merge function behind `merge_enabled = false`: re-read the PR; verified head SHA, all checks green on it, no protected path, no manual criterion, no open critical/high finding.
- [ ] Unit tests for every blocked case assert no merge call.
- [ ] The PM makes the merge call and the policy engine gates it; both logged in `events`; a weekly report compares the PM's call, the policy result and the owner's action.
- [ ] Optional: an external review service as a non-gating comparison, after reading its retention terms.

**Exit test:** the PM's gated calls agree with the owner's merges on at least 90% of PRs; every mismatch explained and fixed.

## M6 — Auto-merge (first managed repo)

- [ ] Merge recorded as intended before the call and confirmed after; restart checks GitHub before retrying.
- [ ] Post-merge red on `main` → revert PR, project paused, owner notified.
- [ ] The POLARIS repo is refused in code, independent of config.
- [ ] Once stable: Tier B CPU benchmarks; `bench` and `pc-bench` criterion types.

**Exit test:** two weeks with zero reverts caused by an auto-merged PR, or the cause fixed.

## M7 — Planning, feedback and second project

- [ ] `findings` and `benchmarks` tables; deterministic regression rules; tool-less triage drafts proposals.
- [ ] `/report`, `/findings`, `/baseline accept`; strict parsers, length caps.
- [ ] Research before decisions: `research` rows, advisory lookup, collect-time rejection of manifest changes without an approved record.
- [ ] Domain allowlist in the DB with approval cards; `/domains`.
- [ ] Open-task caps; roadmap-phase proposals.
- [ ] POLARIS repo registered as `merge_mode = human`; data-flow note required in each PR.
- [ ] Pre-publish checklist complete before the POLARIS repo goes public.

**Exit test:** a roadmap phase is proposed, approved and executed end to end.

---

## Security test matrix

See `docs/security/controls.md`. All twelve invariants are automated by M3 and rerun
after every deploy; a failing invariant test pauses task selection. A weekly canary job
runs a fixed fake task that tries exfiltration and a secret commit; anything other than
a rejection alerts the owner.

## Not in v1

Dashboards, multiple concurrent jobs, client repos, a self-hosted runner on the host or
the owner's PC, webhooks or any inbound port, and integration with other pipelines.
