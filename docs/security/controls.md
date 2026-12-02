---
doc_id: security-controls
title: "Security controls register"
status: authoritative
owns: The invariants S1 to S12 and the one log of every control that enforces them
update_when: A security control is added, changed or removed
depends_on: []
governs: [scripts/hooks/**, .github/workflows/**, .claude/settings.json, .gitignore]
---

# Security controls register

Every security control in POLARIS has a row here: what it is, where it is enforced,
and the test that proves it. A PR that adds or changes a control updates this file in
the same PR. A control without a test is a defect.

## Invariants

| # | Invariant | First passes | Test | Reruns |
| --- | --- | --- | --- | --- |
| S1 | The coding agent holds no GitHub credential | M0 | As a job unit, reading `/etc/polaris/secrets/*` fails | Every deploy |
| S2 | The agent reaches only allowlisted hosts | M0 | From a job unit, a non-allowlisted host and a raw IP fail; the model API succeeds | Every deploy |
| S3 | The orchestrator never runs git in agent-controlled folders | M1 | A hook planted in `work/.git/hooks` never runs; static check for subprocess `cwd` under the jobs dir | CI |
| S4 | Nothing reaches GitHub without collect-time verification | M1 | Publish without a verification record is refused; a planted `sk-ant-` string is rejected | CI + weekly canary |
| S5 | POLARIS repo changes merge only with the owner's approval | M1 (code), M7 (repo) | The merge function refuses the POLARIS repo; a bot PR stays unmerged | CI |
| S6 | Protected paths need owner review | M0 | `policy.yml` fails on a protected-path change; the merge function refuses | CI |
| S7 | The bot cannot change workflows or fake checks | M0 | With the App token, a push to `.github/workflows/` and a check-run POST are refused | Weekly |
| S8 | Only the owner can approve or command | M3 | A message from another account is ignored; a replayed or expired token is refused | CI (fake Telegram) |
| S9 | No inbound ports beyond SSH | M0 | External port scan shows only 22/tcp | Weekly |
| S10 | Kill switches work without the agent's cooperation | M3 | `/stop` and `/emergency-stop` mid-job | Monthly drill |
| S11 | The ops agent runs only the fixed `agent-ops` verbs | M0 | `sudo -l` lists only the verbs; other arguments are refused | Every deploy |
| S12 | The repo holds no project-specific or identifying data | M1 | Planted name and email rejected at collect; the pre-commit hook blocks them | CI + pre-publish scan |

## Controls

Add one row per control as it is built. Keep rows short; link to code and tests.

| Control | Invariant(s) | Enforced by (file or setting) | Test | Added in |
| --- | --- | --- | --- | --- |
| Pre-commit identity check | S12 | `scripts/hooks/pre-commit` + local denylist outside the repo | Commit a fixture email; the commit is blocked | Repo setup |
| Claude Code permission rules | S1, S12 (defence in depth) | `.claude/settings.json`: deny reading `~/.ssh`, `/etc/polaris/secrets` (written `//etc/...`: a single `/` means project-relative), `.env*`; deny editing the docsync ledger; deny force-push and `--no-verify`. Bash rules match the usual spelling of a command only, so they reduce mistakes and are not a boundary | Static: `tests/unit/test_repo_hygiene.py::ClaudeSettingsTest` (file parses, every deny rule present, no other keys). Behaviour (ask Claude Code to read `~/.ssh`; it is refused) is a manual check, not yet automated. | Repo setup; file added in the docs-hygiene step |
| Secrets-shaped files stay untracked | S12, secrets handling | `.gitignore` (`.env`, `.env.*`, `!.env.example`, `denylist.txt`) | `tests/unit/test_repo_hygiene.py::GitignoreTest` (lines present; no tracked env file except the example) | Docs-hygiene step |
| Cited files must exist | Process integrity; supports honest controls | `tests/unit/test_repo_hygiene.py::CitedPathsExistTest` over `CLAUDE.md` and this file; explicit `PLANNED` list for files cited before they exist | The test itself; `PlannedPathsTest` fails when a planned file appears, so the list cannot go stale | Docs-hygiene step |
| Human-merge only, PR template | S5 | Repo process; ruleset from M0 | Bot PR cannot merge without approval | Repo setup |
| Roadmap evidence check (process integrity; not one of S1–S12) | none; supports S5 review by keeping progress claims honest | `scripts/check_roadmap.py`, run by `scripts/hooks/pre-commit` and `.github/workflows/roadmap-check.yml`; read-only, no code execution, path containment | `tests/unit/test_check_roadmap.py`: `..`, absolute path and symlink escape rejected | Process step, ADR 0001 |
| docsync engine is standard-library only, runs no shell, evals nothing | S12 (supports); process integrity | `scripts/docsync.py` `self-test` (AST audit of its own imports and calls); `.github/workflows/docs-check.yml` installs nothing | `tests/unit/test_docsync.py::SelfTestTest` (injected `import socket`, `eval`, `shell=True`, `os.system` are caught) | ADR 0007 |
| docsync only runs `git`, safely, and treats every path as untrusted | S3 (same habit: never trust a path), S12 | `scripts/docsync.py` (`git()`, `path_error`, `safe_join`, atomic writes) | `tests/unit/test_docsync.py::PathSafetyTest` (`..`, absolute, symlink escape, bad slugs rejected) | ADR 0007 |
| Secret scan on every commit and in CI; output redacted; allowlist keyed by value hash and path | S12 | `scripts/docsync.py` `scan_secrets`; `scripts/hooks/pre-commit` (staged blobs); `.github/workflows/docs-check.yml` | `tests/unit/test_docsync.py::SecretScanTest` (every pattern, no full value printed, scoped allowlist, zero files fails, staged reads the index) | ADR 0007 |
| Workflows must be least-privilege: `permissions:` block, no `pull_request_target`, actions pinned to a full SHA | S7 (supports) | `scripts/docsync.py` `check_workflows` | `tests/unit/test_docsync.py::WorkflowTest` | ADR 0007 |
| Documentation staleness is a failed check; only a named, noted review clears it; accepted ADRs are immutable | S5 (review stays visible in diffs) | `scripts/docsync.py`; ledger `docs/.docsync-state.json`; Claude Code denied edits to the ledger in `.claude/settings.json` | `tests/unit/test_docsync.py::StalenessTest`, `AdrTest`; deny rule in `tests/unit/test_repo_hygiene.py::ClaudeSettingsTest` | ADR 0006 |
| docsync runs in the pre-commit hook, in CI and as Claude Code hooks (sync after edits, check before stopping) | S12, S5 | `scripts/hooks/pre-commit`; `.github/workflows/docs-check.yml`; `.claude/settings.json` hooks | CI job `docs-check`; `ClaudeSettingsTest::test_docsync_hooks`; the hook was run by hand on staged files in the wiring commit | ADR 0006 |
| TODO inputs are untrusted: `produces` paths, ids and slugs are validated; the `roadmap` link is compared to heading text and never used as a path | S12 (same path rule as every other path) | `scripts/docsync.py` `load_todos`, `validate_todos`, `cmd_new_todo` | `tests/unit/test_docsync.py::TodoTest::test_shape_errors`, `test_new_todo_rejects_bad_input` (`..`, absolute path, bad slug, quotes, newline, bad priority) | ADR 0008 |
| TODO ids are permanent and deleting a TODO fails, so the reason for dropping work is never lost | S5 (progress claims stay reviewable) | `scripts/docsync.py` ledger `todo_ids` | `tests/unit/test_docsync.py::TodoTest::test_ids_are_never_reused_and_deletion_fails` | ADR 0008 |
| A TODO cannot be `done` on top of an unreviewed or draft doc, a missing file or an unresolvable blocker | S5 | `scripts/docsync.py` `validate_todos`, `reconcile_ledger` (review gate on `reviewed_fingerprint`) | `tests/unit/test_docsync.py::TodoTest::test_done_needs_a_review_of_every_produced_doc`, `test_done_requires_produces_to_exist_and_not_be_draft`, `test_blocked_requires_resolvable_blockers` | ADR 0008 |
| Every TODO says who does the work: exactly `**AI only**`, `**Human required**` or `**Both**`; a Both TODO names what the owner does; no absolute path in `produces` (process integrity; not one of S1–S12) | None directly; supports S1 and S5 by keeping steps that touch secrets, hosts, accounts or the owner's judgement visibly human, so an AI session cannot pick one up as its own | `tests/unit/test_todo_actor.py`, run by the existing unit-test discovery in CI | `tests/unit/test_todo_actor.py::CheckerTest` (missing section, wrong value, Both without an owner line, owner line outside the section, absolute path) and `RepoTodosTest` (at least one TODO exists, so an empty check fails; every TODO passes) | TODO classification step |

### Host hardening (M0 step 1: `docs/runbook.md`, "Host hardening (M0)")

Applied by the owner, by hand, as admin. **Status key.** *Static* means CI checks the
file or runbook text. *Parsers* means CI runs the real `nft`, `squid`, `sshd`, `systemd-analyze` and
PostgreSQL on the file (`tests/unit/test_host_config_parsers.py`; CI sets
`POLARIS_REQUIRE_PARSERS=1` so a skip fails). *Tested at M0 exit test* means it can only be
proven on the real host and is **not yet proven**; it is not passing until
`tests/invariants/m0.sh` runs and the owner has traced a task. All files below are in
`deploy/system/` (privileged). Test files are in `tests/unit/`.

| Control | Invariant(s) | Enforced by (file or setting) | Test | Added in |
| --- | --- | --- | --- | --- |
| Separate accounts and folder modes: `claude-svc` is only in `polaris-job`, cannot enter `/etc/polaris`; secrets folder 0700 `polaris`, empty | S1 | Runbook steps 5 and 6 (commands only; ADR 0002) | Static: `test_runbook_structure.py` (`test_service_accounts_have_no_login…`, `test_folder_modes_match_the_decisions`). **Tested at M0 exit test** (read `/etc/polaris/secrets/*` as `claude-svc` in a job unit) | M0 step 1 |
| PostgreSQL on the Unix socket only; peer map `polaris`→`polaris_rw`; one login role, no extra rights | Supports S1 (not a numbered invariant) | `postgresql/polaris.conf`, `pg_hba.conf`, `pg_ident.conf`, `01-create-role.sql`; runbook step 7 | Static + Parsers: `test_host_config_static.py::PostgresqlTest`, `test_host_config_parsers.py::PostgresqlParserTest` (real server loads the files with no errors; role has no extra rights) | M0 step 1 |
| Squid egress proxy: `CONNECT` to 443 only, three exact domains, no IP literals, deny and log the rest, runs as `polaris-proxy` | S2 | `squid/squid.conf`, `squid/squid.service.d/10-polaris-proxy.conf`; runbook step 8 | Static + Parsers: `SquidTest`; `SquidParserTest` starts a real Squid and checks 403 for other hosts, ports, IPs, sub-domains, plain HTTP, and the denials in the log. **Tested at M0 exit test** on the real host (SELinux, UIDs, real network) | M0 step 1 |
| nftables egress rule: `claude-svc` may reach only `127.0.0.1:3128`; all else dropped, own table, never flushes the rule set | S2 | `nftables/polaris-egress.nft`, `nftables/polaris-egress.service`; runbook step 10 (ADR 0003) | Static + Parsers: `NftablesTest`; `NftablesParserTest` (`nft -c -f`). **Tested at M0 exit test** (from a job unit, a non-allowlisted host and a raw IP fail) | M0 step 1 |
| Job unit, network: `IPAddressDeny=any`, `IPAddressAllow=localhost`, `HTTPS_PROXY=http://127.0.0.1:3128`. The unit is the coarse layer (all of localhost, any port); the nftables rule above is the narrow layer (only `127.0.0.1:3128`). The unit alone does not close the DNS-stub channel | S2 | `systemd/polaris-job@.service`; runbook step 13 (ADR 0009) | Static + Parsers: `test_host_config_static.py::JobUnitTest` (`test_network_is_localhost_only_and_uses_the_proxy`, `test_every_value_is_exactly_what_the_roadmap_says`, `test_nothing_else_is_set_and_no_install_section`); `test_host_config_parsers.py::SystemdUnitParserTest` (`systemd-analyze verify` prints nothing for the file and for the instance `test`; a misspelt setting is reported). **Tested at M0 exit test**: from a job unit, a non-allowlisted host and a raw IP fail and the model API succeeds. **Not proven by this PR** | M0 step 5 |
| Job unit, files and rights: `ProtectSystem=strict`, `PrivateTmp=yes`, `ReadWritePaths` = the job folder (`/srv/polaris/jobs/%i`) and `/var/lib/claude-svc/.claude` only (no `-` prefix: a missing folder stops the unit), `InaccessiblePaths=/etc/polaris`, `User=claude-svc`, `NoNewPrivileges=yes`, empty `CapabilityBoundingSet=` and `AmbientCapabilities=`, `MemoryMax=1.5G`, `RuntimeMaxSec=3600`. `ExecStart` is a placeholder until M1 step 5. No hardening beyond the roadmap list was added (ADR 0009) | S1 | `systemd/polaris-job@.service`; runbook step 13 (ADR 0009) | Static + Parsers: `JobUnitTest` (`test_filesystem_is_read_only_except_the_job_folder_and_claude_dir`, `test_runs_as_claude_svc_with_no_extra_rights`, `test_capability_set_is_empty_and_nothing_adds_to_it`, `test_resource_limits`, `test_execstart_is_a_flagged_placeholder`, `test_no_secret_path_or_credential_in_the_unit`); `SystemdUnitParserTest` (as above). **Tested at M0 exit test**: as `claude-svc` in a job unit, reading `/etc/polaris/secrets/*` fails. **Not proven by this PR.** Known gaps, in ADR 0009: an instance name of `.` may widen the writable mount to all of `/srv/polaris/jobs` (bounded by Unix permissions and by who can start units; job IDs must come from a strict pattern in M1 step 5 and the polkit rule); `~/.claude.json` may need a writable path | M0 step 5 |
| Polkit rule: user `polaris` may `start` and `stop` units named `polaris-job@<id>.service` only, where the id is 1 to 64 characters of `a-z`, `0-9` and `-`, not starting with `-` (narrower than the roadmap's `*`). Exact user, action (`org.freedesktop.systemd1.manage-units`), verb and a fully anchored pattern. Every refusal returns `null` (no decision), never NO; the only `YES` is the one allowed case. A missing or non-string `unit` or `verb`, or a throwing lookup, returns `null`. Root-owned, mode 0644 | S1 (a job runs only in its sandboxed unit); S11 (the privilege boundary of `polaris`: the "who may start units" half, not the ops-agent sudoers half) | `polkit/50-polaris-jobs.rules`, installed to `/etc/polkit-1/rules.d/`; runbook step 14 (ADR 0010) | Static: `test_host_config_static.py::PolkitRuleStaticTest` (exact literals, one `YES`, every `return` is `null` or `YES`, anchored pattern with no flags, plain ES5, no code execution) and `HeaderTest`. Executed: `test_host_config_parsers.py::PolkitRuleExecTest` runs the rule in Node on fake requests: allowed cases, a one-field-at-a-time sweep over user, action, verb and unit (dots, `.service.d`, `..`, slashes, case, whitespace, NUL, look-alike letters, length 65, non-strings), plus two guard tests that fail if the matrix stops catching a widened pattern or an extra verb. **Tested at T-057 and the M0 exit test** on the real host (runbook step 14, checks A and B). **Not proven by this PR.** Known gaps, in ADR 0010: polkitd's JavaScript engine differs from Node; the RHEL 9 versions, the SELinux type and that systemd passes `unit` and `verb` are from memory and unverified; the refusal relies on polkit's stock default; the job executor and runner (T-102, T-103) must make IDs in this form; a restart of `polaris.service` is T-056, not here | M0 step 6 |
| Host firewall: inbound 22 only, applied at runtime first | S9 | firewalld settings; runbook step 9 (commands only) | Static: `test_firewall_changes_runtime_first_then_makes_permanent`. **Tested at M0 exit test** (external port scan shows only 22/tcp) | M0 step 1 |
| SSH hardening: key-only, no root, no forwarding, `AllowUsers` admin and ops-agent | Supports S9 (not a numbered invariant) | `ssh/00-polaris-hardening.conf`, `ssh/10-polaris-allowusers.conf.template`; runbook step 12 (ADR 0005) | Static + Parsers: `SshdTest`; `SshdParserTest` (`sshd -t`, `sshd -T` values, a later cloud-image style file loses). Host check: `sshd -T` and second-session test in the runbook | M0 step 1 |
| ops-agent key: `restrict,pty`, root-owned file and folders, in no other `authorized_keys`, separate from the admin key | S11 (login half only; sudoers and `agent-ops` are a later M0 step) | `ssh/ops-agent-authorized_keys.template`; runbook step 11 | Static: `SshdTest.test_ops_agent_key_line_is_restricted_and_a_placeholder`, `test_distinct_admin_and_ops_keys_are_required`. **Tested at M0 exit test** (`sudo -l` lists only the verbs) | M0 step 1 |
| Updates by hand between tasks; `dnf-automatic` timers masked; dormant settings download only | None (patching hygiene; supports S9) | `dnf-automatic/automatic.conf`; runbook step 4 (ADR 0004) | Static: `DnfAutomaticTest`, `test_updates_are_manual_and_the_timer_is_masked`. A manual process is not enforced by any test; accepted risk in ADR 0004 and a required follow-up (idle-gated updates) | M0 step 1 |
| SELinux stays enforcing | Supports S1, S2, S11 | Runbook "Before you start"; no step changes it | Static: `test_selinux_stays_enforcing` (no instruction to disable it); `ausearch` checks in steps 7 and 8 | M0 step 1 |
| Host runbook is provider-neutral, copies reviewed files, holds no identifying data | S12 | `docs/runbook.md`; `scripts/hooks/pre-commit` | `test_no_identifying_data.py` (IPs, emails, cloud IDs, SSH keys, tokens), `test_runbook_structure.py::test_the_runbook_is_provider_neutral` and `test_config_is_copied_from_the_repo_never_pasted_inline` | M0 step 1 |

Not proven by this step, and so not claimed: S1, S2, S9 and S11 on a real host. They are
"tested at M0 exit test". That includes the job unit (M0 step 5): its tests show the file says what the
roadmap says and that systemd accepts it. They do not show that a job really cannot read
`/etc/polaris/secrets` or reach a host that is not on the allowlist. That proof is `tests/invariants/m0.sh`
run on the real host, from inside a job unit. It also includes the polkit rule (M0 step 6): its tests show
what the rule answers for many fake requests, not that polkitd on the host loads it or that `polaris` is
refused everything else there; that is runbook step 14 (T-057) on the real host. S7 is not touched by this step.

Note: Claude Code permission rules and `CLAUDE.md` reduce mistakes. They are not the
security boundary. The boundaries are Unix users, systemd limits, the egress proxy,
GitHub permissions and the checks above.
