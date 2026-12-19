---
doc_id: private-plan-template
title: "Private plan template"
status: authoritative
owns: What a private plan holds, as a template to copy outside the repository
update_when: The roadmap defers a new kind of detail to the private plan, or the reconcile process changes
depends_on: []
---

# Private plan template

**Copy this file outside the repository, then fill it in there.** Keep your copy in a
password manager or a private notes app. Never fill it in here, and never commit a filled-in
copy: it holds real details that invariant S12 keeps out of this repo. Claude Code never
reads or holds your copy. The values below are fictional (`example-host`, `owner@example.com`).

Why it exists: your private plan is the source for decisions. `docs/plan/roadmap.md` is its
generic copy. When you change a decision, change your plan first, then the roadmap in a PR
(`docs/process/session-loop.md`, "Keeping the plan in sync"). Config keys are not repeated
here: see `config.example.toml`.

## 1. Identity of this instance

Real values only in your copy.

- Host name and how you reach it: `example-host`, port `<port>`, admin account `admin`.
- The machine it runs on, and the guest OS version.
- Managed repos: `example-project`, `example-repo`. `merge_mode` for each.
- Your GitHub owner and the App name.

## 2. Credentials: where each one lives

Locations only. Never the secrets themselves.

| Credential | Password-manager entry | File on the host |
| --- | --- | --- |
| GitHub App key | `<entry name>` | `/etc/polaris/secrets/<file>` |
| Deploy key | `<entry name>` | `<path>` |
| Telegram bot token and your user ID | `<entry name>` | `<path>` |
| OpenRouter keys (one per role) and their credit limits | `<entry name>` | `<path>` |
| `age` private key (never on the host) | `<entry name>` | none |
| Backup bucket access (create-only) | `<entry name>` | `<path>` |

## 3. Host profile

- Profile: reference, intermittent, migrated, metered, local inference.
- The `[host]` values you set, for example CPU, memory, disk, the free-disk guard.
- SSH path: a relay tunnel, or a localhost-only forward on NAT. With no relay, `fencing`
  is `none`.
- Which copy of the disk is the only live one, and where a retired copy is kept cold.

## 4. Rulings and decisions

- Each owner ruling (for example Q1 to Q9, A1) with its date.
- Any place you chose differently from the generic roadmap, and why.
- ADRs you accepted or rejected, with dates.

## 5. Out-of-band stops

How you stop POLARIS when the host cannot be asked:

- Suspend the GitHub App installation.
- Disable auto-merge, or close open PRs, on GitHub.
- Power off the host.

## 6. Recovery

- Where the clean-boot snapshot is and the date you took it. No resource IDs in the repo.
- Where encrypted backups go, and the steps you would take to restore.

## 7. Reconciliation log

One line each time you compare this plan with `docs/plan/roadmap.md`:

| Date | Agreed? | Differences found, and which side you changed |
| --- | --- | --- |
| `YYYY-MM-DD` | yes / no | |

When the plan and the roadmap agree, set `Last reconciled with private plan` in the
roadmap to that date. Only you do this. Claude Code does not.
