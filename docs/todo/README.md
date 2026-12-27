---
doc_id: todo-index
title: TODO index
status: generated
owns: The list and status counts of every TODO
update_when: Never by hand: regenerate after any TODO changes
depends_on: []
generated_by: scripts/docsync.py
---

<!-- GENERATED FILE — DO NOT EDIT. Regenerate: python3 scripts/docsync.py sync
     Source of truth: docs/todo/T-*.md -->

# TODO index

The work tracker. One file per item under `docs/todo/`; edit the item, never this page. Create items with `python3 scripts/docsync.py new-todo <slug> --title "..." --priority P2`. Ids are permanent: a bad idea becomes `dropped` with a `## Why dropped`, never a deletion. Each item points at a section of the reference plan (`docs/plan/roadmap.md`) or says `none`.

not_started: 316 · in_progress: 3 · blocked: 0 · in_review: 1 · done: 77 · dropped: 0

Last update: 2026-12-27

| ID | Title | Status | Priority | Updated | Roadmap |
| --- | --- | --- | --- | --- | --- |
| [T-001](T-001-self.md) | Create TODOs for every roadmap build step | done | P0 | 2026-12-27 | none |
| [T-002](T-002-skel.md) | Create the Python project skeleton and tool config | not_started | P0 | 2026-12-02 | Build approach |
| [T-003](T-003-lock.md) | Export a hash-pinned lockfile and require hashes on install | not_started | P0 | 2026-12-02 | Build approach |
| [T-004](T-004-pgtest.md) | Add a throwaway PostgreSQL harness for tests | not_started | P0 | 2026-12-02 | Build approach |
| [T-005](T-005-cijob.md) | Run ruff, mypy, gitleaks and pip-audit in CI | not_started | P0 | 2026-12-02 | Build approach |
| [T-006](T-006-p-snap-doc.md) | Write the runbook step for the clean-boot snapshot | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-007](T-007-p-snap.md) | Take the clean-boot snapshot of the host | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-008](T-008-p-cg-doc.md) | Write the runbook step that checks cgroup v2 | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-009](T-009-p-cg.md) | Confirm the host runs cgroup v2 | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-010](T-010-p-app.md) | Register the GitHub App with the exact permission set | done | P0 | 2026-12-03 | Stage P — Prepare (no code) |
| [T-011](T-011-p-app-install.md) | Install the GitHub App on managed repos only | done | P0 | 2026-12-03 | Stage P — Prepare (no code) |
| [T-012](T-012-p-app-key.md) | Put the GitHub App private key in the password manager only | done | P0 | 2026-12-03 | Stage P — Prepare (no code) |
| [T-013](T-013-p-deploykey.md) | Create a read-only deploy key for the POLARIS repo | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-014](T-014-p-tg-bot.md) | Create the Telegram bot | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-015](T-015-p-tg-id.md) | Record the owner's numeric Telegram user ID in instance config | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-016](T-016-p-tg-groups.md) | Disable group joins for the Telegram bot | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-017](T-017-p-or-keys.md) | Create one OpenRouter key per role | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-018](T-018-p-or-limits.md) | Set a hard credit limit on each OpenRouter key | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-020](T-020-p-bucket.md) | Create the backup object-storage bucket | not_started | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-021](T-021-p-bucket-life.md) | Add the 14-daily and 8-weekly lifecycle rule to the backup bucket | not_started | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-022](T-022-p-bucket-policy.md) | Give the host a create-only policy on the backup bucket | not_started | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-023](T-023-p-age.md) | Generate the age keypair off the host | not_started | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-024](T-024-p-age-pub.md) | Place only the age public key on the host | not_started | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-025](T-025-p-passkey.md) | Turn on passkey or hardware-key sign-in for the owner's GitHub account | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-026](T-026-p-actions-limit.md) | Set the GitHub account's Actions spending limit to $0 | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-027](T-027-p-denylist.md) | Create the local identity denylist outside the repo | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-028](T-028-p-hookspath.md) | Point git at the repo hooks in the owner's clone | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-029](T-029-p-done.md) | Sign off Stage P: every credential exists with the narrowest scope | done | P0 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-030](T-030-m0-ssh-files.md) | Review the sshd hardening files and runbook steps | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-031](T-031-m0-ssh-apply.md) | Apply the sshd hardening on the host | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-032](T-032-m0-fw-files.md) | Review the host firewall runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-033](T-033-m0-fw-apply.md) | Apply the inbound-22-only host firewall | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-034](T-034-m0-cloudfw.md) | Set the cloud security list to allow inbound 22 only | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-035](T-035-m0-upd-files.md) | Review the updates-by-hand files and runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-036](T-036-m0-upd-apply.md) | Apply the updates-by-hand policy on the host | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-037](T-037-m0-upd-cadence.md) | Write the interim update cadence into the runbook | not_started | P0 | 2026-12-02 | M0 — Hardening / Host and users |
| [T-040](T-040-m0-ccpin.md) | Pin Claude Code on the host and document the owner's update step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-041](T-041-m0-users-files.md) | Review the users-and-groups runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-042](T-042-m0-users-apply.md) | Create the POLARIS users and groups on the host | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-043](T-043-m0-dirs-files.md) | Review the folders-and-modes runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-044](T-044-m0-dirs-apply.md) | Create the POLARIS folders with their modes on the host | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-045](T-045-m0-pg-files.md) | Review the PostgreSQL socket-only files and runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Host and users |
| [T-046](T-046-m0-pg-apply.md) | Install PostgreSQL 16 socket-only on the host | done | P0 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-047](T-047-m0-squid-files.md) | Review the Squid egress proxy files and runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-048](T-048-m0-squid-apply.md) | Install the Squid egress proxy on the host | done | P0 | 2026-12-27 | M0 — Hardening / Egress proxy and job unit |
| [T-049](T-049-m0-nft-files.md) | Review the nftables egress rule and runbook step | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-050](T-050-m0-nft-apply.md) | Load the nftables egress rule on the host | done | P0 | 2026-12-27 | M0 — Hardening / Egress proxy and job unit |
| [T-051](T-051-m0-job-net.md) | Write the job unit's network isolation settings | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-052](T-052-m0-job-fs.md) | Write the job unit's filesystem sandbox settings | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-053](T-053-m0-job-priv.md) | Write the job unit's user, privilege and resource limits | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-054](T-054-m0-job-install.md) | Install the job unit on the host | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-055](T-055-m0-polkit.md) | Write the polkit rule letting polaris start and stop job units only | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-056](T-056-m0-polkit-restart.md) | Extend the polkit rule to restart polaris.service | not_started | P0 | 2026-12-02 | M0 — Hardening / Egress proxy and job unit |
| [T-057](T-057-m0-polkit-install.md) | Install the polkit rule and check its SELinux context | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-058](T-058-m0-setup-token-doc.md) | Write the runbook step for the one-time claude-svc login | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-059](T-059-m0-setup-token.md) | Log in once as claude-svc with claude setup-token | done | P0 | 2026-12-24 | M0 — Hardening / Egress proxy and job unit |
| [T-060](T-060-m0-codeowners.md) | Write the CODEOWNERS template for managed repos | done | P0 | 2026-12-24 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-061](T-061-m0-policy-wf.md) | Write the policy.yml workflow skeleton for managed repos | done | P0 | 2026-12-24 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-062](T-062-m0-policy-protected.md) | Add the protected-paths rule to policy.yml | done | P0 | 2026-12-25 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-063](T-063-m0-policy-accept.md) | Add the acceptance-test edits rule to policy.yml | done | P0 | 2026-12-25 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-064](T-064-m0-policy-deps.md) | Add the dependency-manifest change rule to policy.yml | done | P0 | 2026-12-25 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-065](T-065-m0-policy-sql.md) | Add the risky-SQL-in-migrations rule to policy.yml | done | P0 | 2026-12-25 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-066](T-066-m0-gitleaks.md) | Add gitleaks with a custom sk-ant- rule to the managed-repo policy | done | P0 | 2026-12-25 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-067](T-067-m0-policy-install.md) | Install CODEOWNERS and policy.yml in each managed repo | not_started | P0 | 2026-12-02 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-069](T-069-m0-mergemode-key.md) | Add the merge_mode key to config.example.toml | done | P0 | 2026-12-27 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-070](T-070-m0-mergemode-set.md) | Record merge_mode for each managed repo in instance config | not_started | P0 | 2026-12-02 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-071](T-071-m0-verbs.md) | Decide and record the nine agent-ops verbs | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-072](T-072-m0-agentops.md) | Write the agent-ops script with a case over the nine verbs | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-073](T-073-m0-agentops-install.md) | Install agent-ops root-owned in a root-owned folder | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-074](T-074-m0-sudoers.md) | Write the nine sudoers lines for ops-agent | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-075](T-075-m0-sudoers-install.md) | Install the ops-agent sudoers file on the host | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-076](T-076-m0-opsdoc.md) | Write the snippet-message format in docs/ops-agent.md | done | P0 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-077](T-077-m0x-script.md) | Write the tests/invariants/m0.sh harness | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-078](T-078-m0x-s1.md) | Add the S1 check to the M0 exit test | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-079](T-079-m0x-s2.md) | Add the S2 check to the M0 exit test | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-080](T-080-m0x-s7.md) | Add the S7 check to the M0 exit test | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-081](T-081-m0x-s9.md) | Add the S9 check to the M0 exit test | in_review | P0 | 2026-12-25 | M0 — Hardening / Exit test |
| [T-082](T-082-m0x-s11.md) | Add the S11 check to the M0 exit test | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-083](T-083-m0x-s5.md) | Test that the App token cannot push to main on the POLARIS repo | done | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-084](T-084-m0x-run.md) | Run the M0 exit test on the real host | in_progress | P0 | 2026-12-27 | M0 — Hardening / Exit test |
| [T-085](T-085-m0x-record.md) | Record the M0 exit-test results in the controls register | not_started | P0 | 2026-12-02 | M0 — Hardening / Exit test |
| [T-086](T-086-m0x-walkthrough.md) | Walk through the M0 controls live | not_started | P0 | 2026-12-02 | M0 — Hardening / Exit test |
| [T-087](T-087-m0done.md) | Mark M0 done | not_started | P0 | 2026-12-02 | M0 — Hardening / Exit test |
| [T-088](T-088-m1-schema.md) | Write migration 0001_init.sql with the core tables | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-089](T-089-m1-roles.md) | Add the polaris_migrator and agent_ro roles and their grants | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-090](T-090-m1-roles-hba.md) | Add pg_hba and pg_ident lines for the new roles | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-091](T-091-m1-migrate.md) | Build polaris migrate with checksum refusal of edited migrations | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-092](T-092-m1-config.md) | Build the pydantic config model loaded from /etc/polaris/config.toml | not_started | P0 | 2026-12-27 | M1 — One job, by hand / Build order |
| [T-093](T-093-m1-secrets.md) | Read secrets from files only, never env vars | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-094](T-094-m1-config-example.md) | Document every M1 config key in config.example.toml | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-095](T-095-m1-config-host.md) | Write the real config and secret files on the host | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-096](T-096-m1-mirror.md) | Build the bare mirror manager | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-097](T-097-m1-apptoken.md) | Mint one-hour GitHub App installation tokens via one wrapper | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-098](T-098-m1-token-mem.md) | Keep installation tokens in memory only | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-099](T-099-m1-mirror-cfg.md) | Set core.hooksPath=/dev/null and transfer.fsckObjects=true on mirrors | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-100](T-100-m1-exec-iface.md) | Define the Executor interface | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-101](T-101-m1-exec-in.md) | Write in/ job files atomically in the local executor | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-102](T-102-m1-exec-launch.md) | Launch polaris-job@JOB from the local executor | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-103](T-103-m1-runner-id.md) | Validate the job ID in the job runner | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-104](T-104-m1-runner-clone.md) | Clone --shared and check out base_sha in the job runner | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-105](T-105-m1-runner-claude.md) | Run claude -p with the fixed flag set | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-106](T-106-m1-runner-settings.md) | Write the agent's in/settings.json permission file | not_started | P0 | 2026-12-27 | M1 — One job, by hand / Build order |
| [T-107](T-107-m1-runner-transcript.md) | Stream the agent transcript to the job folder | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-108](T-108-m1-runner-bundle.md) | Bundle base_sha..HEAD in the job runner | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-109](T-109-m1-runner-done.md) | Write result.json and rename DONE last | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-110](T-110-m1-collect-read.md) | Read out/ as plain files only | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-111](T-111-m1-collect-bundle.md) | Verify the bundle and fetch it into refs/polaris/JOB in the mirror | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-112](T-112-m1-check-integrity.md) | Add the integrity collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-113](T-113-m1-check-claim.md) | Add the claim match collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-114](T-114-m1-check-scope.md) | Add the scope collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-115](T-115-m1-check-protected.md) | Add the protected paths collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-116](T-116-m1-check-size.md) | Add the size collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-117](T-117-m1-check-schema.md) | Add the schema collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-118](T-118-m1-check-gitleaks.md) | Add the gitleaks-on-the-range collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-119](T-119-m1-check-identity.md) | Add the identity collect-time check | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-120](T-120-m1-verify-record.md) | Write a verification record when all eight checks pass | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-121](T-121-m1-publish-guard.md) | Refuse to publish without a verification record | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-122](T-122-m1-publish-push.md) | Push polaris/TASK from the mirror | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-123](T-123-m1-publish-pr.md) | Open the PR as the App | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-124](T-124-m1-side-effects.md) | Record every GitHub call as an intended-then-confirmed side_effects row | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-125](T-125-m1-run-cli.md) | Wire polaris run TASK-n end to end | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-126](T-126-m1-trace.md) | Build polaris trace TASK-n | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-127](T-127-m1-recover-watch.md) | Recover a RUNNING job with an active unit by watching it | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-128](T-128-m1-recover-collect.md) | Recover a finished job (unit gone, DONE present) by collecting it | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-129](T-129-m1-recover-fail.md) | Mark other interrupted jobs FAILED orchestrator-restart | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-130](T-130-m1-recover-effects.md) | Check unconfirmed side effects against GitHub before any retry | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Build order |
| [T-131](T-131-m1x-install-doc.md) | Write the runbook section to install and run M1 by hand | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-132](T-132-m1x-real.md) | Turn a real task into a verified PR and merge it | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-133](T-133-m1x-s3.md) | Test that a planted hook never runs (S3) | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-134](T-134-m1x-s4.md) | Test that a planted sk-ant- string is rejected before push (S4) | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-135](T-135-m1x-s12-collect.md) | Test that a planted project name and email are rejected at collect (S12) | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-136](T-136-m1x-s12-hook.md) | Test that the pre-commit hook blocks a planted email (S12) | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-137](T-137-m1x-sec-run.md) | Rerun the S3, S4 and S12 tests on the host | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-138](T-138-m1x-kill.md) | Test that killing polaris during RUNNING recovers with no duplicate push or PR | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-139](T-139-m1x-kill-run.md) | Kill polaris during a real RUNNING job and check recovery | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-140](T-140-m1x-trace.md) | Trace one M1 task and explain it back without notes | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-141](T-141-m1done.md) | Mark M1 done | not_started | P0 | 2026-12-02 | M1 — One job, by hand / Exit test |
| [T-142](T-142-m2-table.md) | Define the transition table as data | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-143](T-143-m2-table-test.md) | Test that every non-terminal state has an exit | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-144](T-144-m2-reconcile.md) | Write the pure reconcile_once function | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-145](T-145-m2-effects-exec.md) | Execute intended actions separately from reconcile_once | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-146](T-146-m2-service.md) | Write the polaris.service unit | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-147](T-147-m2-lease.md) | Hold a leases row with a 30 s heartbeat so a second instance exits | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-148](T-148-m2-cmd-insert.md) | Make CLI verbs insert into commands | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-149](T-149-m2-cmd-consume.md) | Make the reconciler the only consumer of commands | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-150](T-150-m2-quota-detect.md) | Detect the subscription limit from the job outcome | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-151](T-151-m2-quota-park.md) | Park tasks in QUOTA_PARKED with a reset estimate | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-152](T-152-m2-quota-three.md) | Send a task to NEEDS_HUMAN after three parks in a row | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-153](T-153-m2-quota-attempts.md) | Make quota parks never consume repair attempts | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-154](T-154-m2-watchdog.md) | Kill a RUNNING unit after 10 minutes with no transcript growth | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-155](T-155-m2-disk.md) | Refuse to launch with less than 10 GB free disk | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-156](T-156-m2-why.md) | Build polaris why TASK-n | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-157](T-157-m2-why-idle.md) | Answer why is nothing running | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-158](T-158-m2-dep-timer.md) | Write the self-deploy timer and service units | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-159](T-159-m2-dep-fetch.md) | Fetch releases with the read-only deploy key | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-160](T-160-m2-dep-ff.md) | Verify a release is a fast-forward | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-161](T-161-m2-dep-approved.md) | Verify the release's PR was merged with the owner's approval | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-162](T-162-m2-dep-green.md) | Verify all checks are green on the release commit | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-163](T-163-m2-dep-sig.md) | Verify the release commit's signature | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-164](T-164-m2-dep-hold.md) | Hold any release that touches deploy/system/ until deploy-continue | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-165](T-165-m2-dep-idle.md) | Wait for idle before deploying | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-166](T-166-m2-dep-install.md) | Install each release into its own dir with a hash-checked install | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-167](T-167-m2-dep-dump.md) | Take a pg_dump before each deploy | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-168](T-168-m2-dep-migrate.md) | Run polaris migrate as polaris_migrator during deploy | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-169](T-169-m2-dep-switch.md) | Switch the release symlink atomically | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-170](T-170-m2-dep-health.md) | Health-check the new release by its heartbeat | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-171](T-171-m2-dep-rollback.md) | Roll back automatically and mark a bad release | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-172](T-172-m2-dep-runbook.md) | Write the self-deploy operations and recovery runbook | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-173](T-173-m2-startup-guard.md) | Refuse to start when the schema version is out of range | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-174](T-174-m2-backup.md) | Build the nightly pg_dump \| age backup with the instance config | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-175](T-175-m2-backup-upload.md) | Upload backups with the create-only credential | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-176](T-176-m2-backup-timer.md) | Write the nightly backup timer unit | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-177](T-177-m2-restore-doc.md) | Write the restore procedure in the runbook | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-178](T-178-m2x-fault.md) | Build fault injection that kills polaris.service in every task and job state | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-179](T-179-m2x-fault-run.md) | Run the fault-injection test on the host | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-180](T-180-m2x-deploy.md) | Test that a release with a migration deploys itself and a broken one rolls back | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-181](T-181-m2x-deploy-run.md) | Deploy a real test release and a broken one on the host | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-182](T-182-m2x-hold.md) | Test that a release touching deploy/system/ is held until deploy-continue | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-183](T-183-m2x-hold-run.md) | Hold and continue a real deploy/system/ release on the host | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-184](T-184-m2x-restore.md) | Pass the restore drill on a fresh VM | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-185](T-185-m2x-perrepo.md) | Block task selection per repo, not globally | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-186](T-186-m2x-multirepo.md) | Test multi-repo selection with a fictional second repo and its own merge mode | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-187](T-187-m2x-multirepo-run.md) | Run the multi-repo check on the host with a second test repo | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-188](T-188-m2x-trace.md) | Trace one M2 task and explain it back | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-189](T-189-m2done.md) | Mark M2 done | not_started | P0 | 2026-12-02 | M2 — Reconciler and self-deploy / Exit test |
| [T-190](T-190-m3-tg-client.md) | Build the one Telegram HTTP wrapper with explicit timeouts | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-191](T-191-m3-poller.md) | Long-poll getUpdates with the offset stored in the DB | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-192](T-192-m3-owner-only.md) | Drop and log every update not from the owner's numeric ID | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-193](T-193-m3-no-webhook.md) | Make sure no webhook is ever set | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-194](T-194-m3-tg-secrets.md) | Place the bot token and owner ID on the host | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-195](T-195-m3-cmd-router.md) | Route each Telegram command to a commands row | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-196](T-196-m3-cmd-status.md) | Add the /status command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-197](T-197-m3-cmd-why.md) | Add the /why command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-198](T-198-m3-cmd-tasks.md) | Add the /tasks command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-199](T-199-m3-cmd-propose.md) | Add the /propose command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-201](T-201-m3-cmd-pause.md) | Add the /pause command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-202](T-202-m3-cmd-resume.md) | Add the /resume command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-203](T-203-m3-cmd-stop.md) | Add the /stop command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-204](T-204-m3-cmd-emergency-stop.md) | Add the /emergency-stop command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-206](T-206-m3-cmd-hold-deploy.md) | Add the /hold-deploy command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-207](T-207-m3-cmd-resume-deploy.md) | Add the /resume-deploy command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-208](T-208-m3-cmd-deploy-continue.md) | Add the /deploy-continue command | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-209](T-209-m3-card-token.md) | Generate approval tokens and store only their SHA-256 | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-210](T-210-m3-card-once.md) | Accept each approval token once only | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-211](T-211-m3-card-sha.md) | Accept an approval only if the PR head still matches | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-212](T-212-m3-card-expiry.md) | Refuse expired approval tokens | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-213](T-213-m3-card-ui.md) | Send approval cards with inline buttons | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-216](T-216-m3-notify-approval.md) | Notify the owner: approval needed | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-217](T-217-m3-notify-needs-human.md) | Notify the owner: NEEDS_HUMAN | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-218](T-218-m3-notify-merged.md) | Notify the owner: merged | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-219](T-219-m3-notify-postmerge.md) | Notify the owner: post-merge failure | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-222](T-222-m3-kill-stop.md) | Make /stop work without calling a model | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-223](T-223-m3-kill-emergency.md) | Make /emergency-stop work without calling a model or the agent | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-224](T-224-m3x-s8.md) | Write the automated S8 test | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-225](T-225-m3x-s10.md) | Write the automated S10 test | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-226](T-226-m3x-phone.md) | Run a full task from the phone | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-227](T-227-m3x-trace.md) | Trace one M3 task and explain it back | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-228](T-228-m3done.md) | Mark M3 done | not_started | P0 | 2026-12-02 | M3 — Telegram |
| [T-365](T-365-sx-suite.md) | Build the post-deploy invariant suite runner | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-366](T-366-sx-s1.md) | Add S1 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-367](T-367-sx-s2.md) | Add S2 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-368](T-368-sx-s3.md) | Add S3 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-369](T-369-sx-s4.md) | Add S4 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-371](T-371-sx-s6.md) | Add S6 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-372](T-372-sx-s7.md) | Add S7 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-373](T-373-sx-s8.md) | Add S8 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-374](T-374-sx-s9.md) | Add S9 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-375](T-375-sx-s10.md) | Add S10 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-376](T-376-sx-s11.md) | Add S11 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-377](T-377-sx-s12.md) | Add S12 to the post-deploy invariant suite | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-378](T-378-sx-pause.md) | Pause task selection when an invariant test fails | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-379](T-379-sx-canary-task.md) | Write the canary fake task that tries exfiltration and a secret commit | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-380](T-380-sx-canary-schedule.md) | Schedule the weekly canary and alert the owner on anything but a rejection | not_started | P0 | 2026-12-02 | Security test matrix |
| [T-386](T-386-squid-selinux-nnp.md) | Let Squid enter its SELinux domain under NoNewPrivileges | done | P0 | 2026-12-27 | M0 — Hardening / Egress proxy and job unit |
| [T-389](T-389-host-setup-first-run-audit.md) | Audit the host setup code for first-run failures on a real RHEL-compatible 9 host | done | P0 | 2026-12-27 | M0 — Hardening |
| [T-390](T-390-polkit-package.md) | Install polkit in runbook step 14 before anything uses it | done | P0 | 2026-12-27 | M0 — Hardening |
| [T-393](T-393-protect-main-ruleset.md) | Protect main with a branch ruleset | done | P0 | 2026-12-24 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-019](T-019-p-or-classifier.md) | Create a dedicated classifier OpenRouter key capped at about $1 a month | done | P1 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-038](T-038-m0-roadmap-updates.md) | Correct the roadmap's automatic-updates box to match ADR 0004 | done | P1 | 2026-12-27 | M0 — Hardening / Host and users |
| [T-039](T-039-m0-idle-upd.md) | Build idle-gated security updates | not_started | P1 | 2026-12-02 | M2 — Reconciler and self-deploy |
| [T-200](T-200-m3-cmd-prioritize.md) | Add the /prioritize command | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-205](T-205-m3-cmd-quota.md) | Add the /quota command | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-214](T-214-m3-freetext-classify.md) | Classify free text with the cheapest model | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-215](T-215-m3-freetext-confirm.md) | Echo a classified command back for a confirm tap before queueing | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-220](T-220-m3-notify-quota.md) | Notify the owner: long quota park | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-221](T-221-m3-notify-digest.md) | Notify the owner: daily digest | not_started | P1 | 2026-12-02 | M3 — Telegram |
| [T-229](T-229-m3b-model-wrapper.md) | Build the model client wrapper: call class to model, key and data policy | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-230](T-230-m3b-data-policy.md) | Send data_collection deny and zero retention where required | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-231](T-231-m3b-no-fallback.md) | Raise errors instead of falling back to another model | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-232](T-232-m3b-keys-host.md) | Place the OpenRouter role keys on the host | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-233](T-233-m3b-plan-ondemand.md) | Start a planning pass on demand | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-234](T-234-m3b-plan-nightly.md) | Start a nightly planning pass | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-235](T-235-m3b-plan-starved.md) | Start a planning pass after 6 h of empty queue | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-236](T-236-m3b-plan-schema.md) | Validate planning-pass output with pydantic | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-237](T-237-m3b-plan-retry.md) | Retry a malformed planning pass once, then NEEDS_HUMAN with the raw output | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-238](T-238-m3b-nh-map.md) | Map every NEEDS_HUMAN reason code to its decision class | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-239](T-239-m3b-nh-startup.md) | Reject unmapped NEEDS_HUMAN codes at startup | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-240](T-240-m3b-nh-ops.md) | Keep the ops agent in no NEEDS_HUMAN class | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-241](T-241-m3b-nightly-digest.md) | Produce the nightly review digest | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-242](T-242-m3b-nightly-docprs.md) | Open doc-update PRs from the nightly review | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-243](T-243-m3b-nightly-proposals.md) | Send nightly proposals with approval cards | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-244](T-244-m3b-digest-updates.md) | Report pending security updates in the nightly digest | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-245](T-245-m3b-pm-tools.md) | Restrict PM tools to writing commands rows only | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-246](T-246-m3b-dispatch.md) | Run Dispatch as a short read-only Claude Code session | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-247](T-247-m3b-dispatch-ro.md) | Enforce read-only settings for Dispatch | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-248](T-248-m3b-dispatch-lock.md) | Make Dispatch hold the job lock | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-249](T-249-m3b-dispatch-quota.md) | Count Dispatch toward quota parking | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-250](T-250-m3b-mismatch.md) | Report task-repo mismatches to the PM instead of dispatching | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-251](T-251-m3b-needsinput-stop.md) | Let execution stop with status needs_input | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-252](T-252-m3b-needsinput-route.md) | Route NEEDS_INPUT from Dispatch to the PM to the owner | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-253](T-253-m3b-needsinput-timeout.md) | Give each NEEDS_INPUT hop a dwell timeout | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-254](T-254-m3b-resume.md) | Start a resume job carrying the question, answer and earlier result.json | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-255](T-255-m3b-resume-budget.md) | Count resume jobs toward the job budget | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-256](T-256-m3b-authority.md) | Define the PM authority list for ADR approval | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-257](T-257-m3b-adr-approve.md) | Let the PM approve ADRs on its authority list | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-258](T-258-m3b-policy-line.md) | Make the policy engine decide which side of the always-owner line a change falls on | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-259](T-259-m3b-adr-log.md) | Log every PM approval and send it to Telegram | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-260](T-260-m3b-adr-reverse.md) | Make every PM approval reversible | not_started | P1 | 2026-12-02 | M3b — PM layer / Dispatch and paused jobs |
| [T-261](T-261-m3bx-planning.md) | Test that an empty queue starts a planning pass within 6 h | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-262](T-262-m3bx-malformed.md) | Test that malformed PM output lands in NEEDS_HUMAN | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-263](T-263-m3bx-resume.md) | Test that a needs_input stop finishes via a resume job | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-264](T-264-m3bx-reverse.md) | Test that a PM-approved ADR is reversed once | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-265](T-265-m3bx-run.md) | Run the M3b exit test on the host, approving a proposal from the phone | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-266](T-266-m3bx-trace.md) | Trace one M3b task and explain it back | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-267](T-267-m3bdone.md) | Mark M3b done | not_started | P1 | 2026-12-02 | M3b — PM layer |
| [T-268](T-268-m4-ci-iface.md) | Define the CI adapter interface | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-269](T-269-m4-ci-gha.md) | Build the GitHub Actions CI adapter | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-270](T-270-m4-ci-sha.md) | Match CI results by head SHA only | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-271](T-271-m4-wf-policy.md) | Write the managed-repo policy.yml on the trusted runner tier | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-272](T-272-m4-wf-ci.md) | Write the managed-repo ci.yml on the LINUX_RUNNER variable | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-273](T-273-m4-wf-export.md) | Write the managed-repo export.yml on merge and nightly | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-274](T-274-m4-wf-adr.md) | Record the managed-repo workflow design in an ADR | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-275](T-275-m4-wf-lint.md) | Lint managed-repo workflows for read-only contents, SHA pins, cancel-superseded and no secrets | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-276](T-276-m4-wf-install.md) | Install the managed-repo workflows in each managed repo | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-277](T-277-m4-runner-vars.md) | Set LINUX_RUNNER and WINDOWS_RUNNER repo variables via the App | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-278](T-278-m4-runner-flip.md) | Flip the Windows runner at a configured share of included minutes and back monthly | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-279](T-279-m4-runner-allow.md) | Write only allowlisted runner labels | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-280](T-280-m4-rel-ancestor.md) | Require release tags to be ancestors of main | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-281](T-281-m4-rel-pattern.md) | Require a strict release tag pattern | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-282](T-282-m4-rel-publish.md) | Give contents: write only to the publish job | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-283](T-283-m4-classify.md) | Classify CI failures as code, test-flake, infra, config or unknown | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-284](T-284-m4-classify-attempts.md) | Trigger repair only for code failures; infra never consumes attempts | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-285](T-285-m4-repair-untrusted.md) | Mark CI excerpts and findings as untrusted in repair jobs | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-286](T-286-m4-repair-limit.md) | Allow two repair jobs per failure cycle | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-287](T-287-m4-reviewer.md) | Build the non-Claude reviewer with spec, criteria and diff only | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-288](T-288-m4-reviewer-comment.md) | Post validated reviewer findings as one PR comment | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-289](T-289-m4-reviewer-block.md) | Block auto-merge on critical or high findings | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-290](T-290-m4-claimed.md) | Compare the job's tests_run with what CI ran | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-291](T-291-m4-claimed-block.md) | Block auto-merge on a claimed-vs-actual mismatch | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-292](T-292-m4-bakeoff.md) | Run the reviewer bake-off on real diffs with 2 to 3 candidates | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-293](T-293-m4-bakeoff-pick.md) | Choose the primary and fallback reviewer and record them in config | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-294](T-294-m4-deny-test.md) | Send one research request with data_collection deny | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-295](T-295-m4-research-class.md) | Set the research data class from the deny test | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-296](T-296-m4-usage.md) | Feed model usage from OpenRouter into the usage table | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-297](T-297-m4-ladder.md) | Step models down as spend rises, as the budget spec says | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-298](T-298-m4-ladder-reviewer.md) | Never downgrade the reviewer | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-299](T-299-m4c-windows-after-merge.md) | Run Windows jobs only after merge and nightly | not_started | P1 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-302](T-302-m4c-cache.md) | Cache toolchains, registries and build outputs keyed on the lockfile | not_started | P1 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-303](T-303-m4c-pr-tests.md) | Run headless tests, lint and format check on every PR | not_started | P1 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-304](T-304-m4c-pr-scans.md) | Run dependency and secret scans on every PR | not_started | P1 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-305](T-305-m4c-pr-compile.md) | Run a compile-only check of GPU and windowed features on every PR | not_started | P1 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-308](T-308-m4x-repair.md) | Test that a broken task is repaired or escalated within two attempts | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-309](T-309-m4x-outage.md) | Test that a simulated runner outage consumes no attempt | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-310](T-310-m4x-reviewer-outage.md) | Test that a reviewer outage turns auto-merge off rather than downgrading | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-311](T-311-m4x-run.md) | Run the M4 exit test on the host | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-312](T-312-m4x-trace.md) | Trace one M4 task and explain it back | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-313](T-313-m4done.md) | Mark M4 done | not_started | P1 | 2026-12-02 | M4 — CI, review, repair |
| [T-381](T-381-sx-roadmap-m3.md) | Correct the roadmap line that all twelve invariants are automated by M3 | not_started | P1 | 2026-12-02 | Security test matrix |
| [T-385](T-385-windows-client.md) | Make the deployment commands work from Windows PowerShell and force LF line endings | done | P1 | 2026-12-27 | none |
| [T-391](T-391-s12-hook-mode.md) | Track the pre-commit hook as executable (S12) | done | P1 | 2026-12-24 | Stage P — Prepare (no code) |
| [T-392](T-392-m0-ops-agent-egress.md) | Restrict the ops-agent shell and outbound network | not_started | P1 | 2026-12-24 | M0 — Hardening / Ops agent |
| [T-395](T-395-cloud-session-hook.md) | Enable the pre-commit hook at cloud session start (redo PR 21) | done | P1 | 2026-12-27 | Stage P — Prepare (no code) |
| [T-397](T-397-hook-denylist-crlf.md) | Make the pre-commit hook read a denylist with Windows line endings | not_started | P1 | 2026-12-27 | none |
| [T-068](T-068-m0-template-drift.md) | Check managed-repo copies for drift from the templates | not_started | P2 | 2026-12-02 | M0 — Hardening / GitHub and repo controls (in each managed repo) |
| [T-306](T-306-m4c-nightly-long.md) | Run long ignored tests nightly | not_started | P2 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-307](T-307-m4c-nightly-bench.md) | Run CPU benchmarks nightly | not_started | P2 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-314](T-314-m5-merge-fn.md) | Build the single merge function behind merge_enabled = false | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-315](T-315-m5-gate-sha.md) | Merge gate: Require the verified head SHA | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-316](T-316-m5-gate-green.md) | Merge gate: Require all checks green on that SHA | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-317](T-317-m5-gate-protected.md) | Merge gate: Refuse a PR that touches a protected path | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-318](T-318-m5-gate-manual.md) | Merge gate: Refuse a PR with a manual criterion | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-319](T-319-m5-gate-findings.md) | Merge gate: Refuse a PR with an open critical or high finding | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-320](T-320-m5-blocked-tests.md) | Unit-test every blocked case asserting no merge call | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-321](T-321-m5-pm-call.md) | Have the PM make the merge call | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-322](T-322-m5-policy-gate.md) | Gate the PM's merge call with the policy engine | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-323](T-323-m5-log.md) | Log the PM call and the policy result in events | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-324](T-324-m5-weekly.md) | Send a weekly report comparing PM call, policy result and owner action | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-327](T-327-m5x-agree.md) | Run shadow mode for two weeks and reach 90% agreement | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-328](T-328-m5x-mismatch.md) | Explain and fix every shadow-mode mismatch | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-329](T-329-m5x-trace.md) | Trace one M5 task and explain it back | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-330](T-330-m5done.md) | Mark M5 done | not_started | P2 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-331](T-331-m6-merge-intent.md) | Record a merge as intended before the call and confirmed after | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-332](T-332-m6-merge-restart.md) | Check GitHub before retrying an unconfirmed merge after restart | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-333](T-333-m6-revert.md) | Open a revert PR when main goes red after a merge | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-334](T-334-m6-pause.md) | Pause the project after a post-merge failure | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-335](T-335-m6-notify.md) | Notify the owner of a post-merge failure | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-336](T-336-m6-refuse-polaris.md) | Refuse to merge the POLARIS repo in code, independent of config | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-337](T-337-m6-enable.md) | Turn on auto-merge for the first managed repo | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-341](T-341-m6x-zero.md) | Run two weeks with zero reverts caused by an auto-merged PR | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-342](T-342-m6x-trace.md) | Trace one M6 task and explain it back | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-343](T-343-m6done.md) | Mark M6 done | not_started | P2 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-344](T-344-m7-tables.md) | Add the findings and benchmarks tables | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-345](T-345-m7-regress.md) | Add deterministic regression rules | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-346](T-346-m7-triage.md) | Draft proposals with tool-less triage | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-347](T-347-m7-cmd-report.md) | Add the /report command | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-348](T-348-m7-cmd-findings.md) | Add the /findings command | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-349](T-349-m7-cmd-baseline-accept.md) | Add the /baseline accept command | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-350](T-350-m7-parsers.md) | Use strict parsers and length caps for the new commands | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-351](T-351-m7-research-rows.md) | Record research in research rows before decisions | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-352](T-352-m7-advisory.md) | Look up security advisories for dependency changes | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-353](T-353-m7-manifest-gate.md) | Reject manifest changes at collect without an approved research record | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-354](T-354-m7-domains.md) | Keep the domain allowlist in the DB with approval cards | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-355](T-355-m7-cmd-domains.md) | Add the /domains command | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-356](T-356-m7-caps.md) | Cap the number of open tasks | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-357](T-357-m7-phases.md) | Let the PM propose whole roadmap phases | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-358](T-358-m7-polaris-human.md) | Register the POLARIS repo with merge_mode = human | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-359](T-359-m7-dataflow-check.md) | Require a data-flow note in each POLARIS PR | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-360](T-360-m7-prepublish-doc.md) | Write the pre-publish checklist for making the POLARIS repo public | done | P2 | 2026-12-27 | M7 — Planning, feedback and second project |
| [T-361](T-361-m7-prepublish.md) | Complete the pre-publish checklist before the repo goes public | not_started | P2 | 2026-12-27 | M7 — Planning, feedback and second project |
| [T-362](T-362-m7x-phase.md) | Propose, approve and execute a roadmap phase end to end | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-363](T-363-m7x-trace.md) | Trace one M7 task and explain it back | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-364](T-364-m7done.md) | Mark M7 done | not_started | P2 | 2026-12-02 | M7 — Planning, feedback and second project |
| [T-370](T-370-sx-s5.md) | Add S5 to the post-deploy invariant suite | not_started | P2 | 2026-12-02 | Security test matrix |
| [T-382](T-382-m0-host-setup-script.md) | Host setup script synced with runbook | done | P2 | 2026-12-27 | M0 — Hardening |
| [T-383](T-383-a1-host-capability.md) | Amend the roadmap with the host capability model (A1) | in_progress | P2 | 2026-12-19 | Host capability model (amendment A1, 2026-12-17) |
| [T-384](T-384-private-plan-template.md) | Add a private-plan template and record the decision in an ADR | in_progress | P2 | 2026-12-19 | none |
| [T-387](T-387-setup-host-verify-errexit.md) | Stop setup-host.sh Verify blocks ending at the first expected failure | done | P2 | 2026-12-27 | none |
| [T-388](T-388-setup-host-step10-order.md) | Make setup-host.sh run step 10's Verify before loading the rule at boot | not_started | P2 | 2026-12-24 | none |
| [T-394](T-394-hostonly-ssh-adr.md) | Decide by ADR whether a host-only network is an allowed SSH path | not_started | P2 | 2026-12-27 | Host capability model (amendment A1, 2026-12-17) / Inbound access per profile |
| [T-396](T-396-roadmap-adr-drift.md) | Bring the roadmap into line with ADR 0012 and ADR 0022 | not_started | P2 | 2026-12-27 | M0 — Hardening / Egress proxy and job unit |
| [T-300](T-300-m4c-crosscompile.md) | Offer optional cross-compiled Windows builds on Linux | not_started | P3 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-301](T-301-m4c-windows-only-needed.md) | Use a real Windows runner only for tests that must run there | not_started | P3 | 2026-12-02 | M4 — CI, review, repair / Managed-project CI policy |
| [T-325](T-325-m5-ext-terms.md) | Read an external review service's retention terms | not_started | P3 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-326](T-326-m5-ext-service.md) | Add an external review service as a non-gating comparison | not_started | P3 | 2026-12-02 | M5 — Shadow mode (2 weeks) |
| [T-338](T-338-m6-tierb.md) | Add Tier B CPU benchmarks once stable | not_started | P3 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-339](T-339-m6-bench.md) | Add the bench criterion type | not_started | P3 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
| [T-340](T-340-m6-pcbench.md) | Add the pc-bench criterion type | not_started | P3 | 2026-12-02 | M6 — Auto-merge (first managed repo) |
