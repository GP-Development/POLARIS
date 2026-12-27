---
doc_id: adr-index
title: Decision record index
status: generated
owns: The list of every decision record and its status
update_when: Never by hand: regenerate after any decision record changes
depends_on: []
generated_by: scripts/docsync.py
---

<!-- GENERATED FILE — DO NOT EDIT. Regenerate: python3 scripts/docsync.py sync
     Source of truth: docs/adr/NNNN-*.md -->

# Architecture decision records

One file per decision. An accepted record is never edited: to reverse it, write a new record that supersedes it. Copy `TEMPLATE.md` or run `python3 scripts/docsync.py new-adr <slug> --title "..."`.

| ADR | Title | Status | Date |
| --- | --- | --- | --- |
| [0001](0001-roadmap-checkbox-evidence.md) | Roadmap checkbox evidence and staleness date | accepted | 2026-12-02 |
| [0002](0002-host-target-and-layout.md) | Host target, accounts, folders and database access | accepted | 2026-12-02 |
| [0003](0003-egress-proxy-and-firewall-rule.md) | Egress proxy and the egress firewall rule | accepted | 2026-12-02 |
| [0004](0004-system-updates-by-hand.md) | System updates: by hand, all updates, timers masked | accepted | 2026-12-02 |
| [0005](0005-ssh-hardening-choices.md) | SSH hardening values and key handling | accepted | 2026-12-02 |
| [0006](0006-adopt-docsync.md) | Adopt docsync: documentation staleness is a build failure | superseded by 0008 | 2026-12-02 |
| [0007](0007-docsync-security-baseline.md) | docsync security baseline | accepted | 2026-12-02 |
| [0008](0008-adopt-todo-tracking.md) | Adopt Keystone TODO tracking; the roadmap becomes reference only | accepted | 2026-12-02 |
| [0009](0009-job-unit-choices.md) | Job unit: paths, placeholder, capability set and what is left out | accepted | 2026-12-02 |
| [0010](0010-polkit-rule-choices.md) | Polkit rule: who, what, which units, and how it falls through | accepted | 2026-12-02 |
| [0011](0011-host-setup-script.md) | Host setup script, kept identical to the runbook | accepted | 2026-12-02 |
| [0012](0012-host-capability-model.md) | Host capability model and interruption tolerance | accepted | 2026-12-17 |
| [0013](0013-private-plan-template.md) | Private-plan template in the repo, filled-in copy outside it | accepted | 2026-12-19 |
| [0014](0014-windows-client-and-line-endings.md) | LF line endings everywhere, and PowerShell forms of the client commands | accepted | 2026-12-23 |
| [0015](0015-squid-selinux-nnp-transition.md) | Allow Squid to enter its SELinux domain under NoNewPrivileges | accepted | 2026-12-24 |
| [0016](0016-squid-package-user-overrides.md) | Replace the Squid package's folder and log rotation rules | accepted | 2026-12-24 |
| [0017](0017-setup-script-checks-run-to-end.md) | Run Verify blocks to their end in the host setup script | accepted | 2026-12-24 |
| [0018](0018-polkit-check-as-root.md) | Runbook Check A asks polkit as root about a polaris process | accepted | 2026-12-24 |
| [0019](0019-polkit-package.md) | Step 14 installs polkit and starts it | accepted | 2026-12-24 |
| [0020](0020-claude-code-install.md) | Install Claude Code from the signed package repo, disabled by default | accepted | 2026-12-24 |
| [0021](0021-defer-routine-backups.md) | Defer the backup bucket and age key until backups are built | accepted | 2026-12-24 |
| [0022](0022-claude-login-method.md) | Log claude-svc in with claude auth login | accepted | 2026-12-24 |
| [0023](0023-agent-ops-verbs.md) | Agent-ops verbs | accepted | 2026-12-24 |
| [0024](0024-codeowners-template-paths.md) | Protected paths in the managed-repo CODEOWNERS template | accepted | 2026-12-24 |
| [0025](0025-policy-workflow-design.md) | Frame of the managed-repo policy.yml and how the owner signs off | accepted | 2026-12-24 |
| [0026](0026-protected-paths-matching.md) | Matching and reporting of protected paths in policy.yml | accepted | 2026-12-25 |
| [0027](0027-policy-content-rules.md) | Content rules of the managed-repo policy.yml | accepted | 2026-12-25 |
| [0028](0028-gitleaks-in-managed-repos.md) | gitleaks in managed repos: pin and scan design | accepted | 2026-12-25 |
| [0029](0029-m0-exit-test-design.md) | How the M0 exit test proves each invariant | accepted | 2026-12-25 |
| [0030](0030-cloud-session-hook.md) | Cloud sessions enable the pre-commit hook at start | accepted | 2026-12-27 |
| [0031](0031-merge-mode-config-shape.md) | Shape of the per-repo merge_mode setting | accepted | 2026-12-27 |
| [0032](0032-public-repo-checklist.md) | Public repository checklist, ahead of M7 | accepted | 2026-12-27 |
