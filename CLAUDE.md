---
doc_id: claude-rules
title: "CLAUDE.md: working rules"
status: authoritative
owns: Rules for every Claude Code session: scope, security, code style, documentation duties and git workflow
update_when: The owner changes how sessions must work, or a rule changes
depends_on: []
---

# CLAUDE.md — working rules for this repository

POLARIS is a single-writer control loop that turns approved tasks into verified,
reviewed pull requests. The build plan is `docs/plan/roadmap.md`. These rules apply
to every session, whatever the task.

## Start here: the session loop

How a build step goes from TODO to merged PR is written in
`docs/process/session-loop.md`. **Read it at the start of every session**, after this
file. The human does not need to paste its prompts; act on them as if they had:

- **Start of a step** (the human names the step or TODO): follow its "Start a step"
  template. Run `python3 scripts/docsync.py status` and `check`, read the TODO, the
  roadmap section and the docs it points to, then propose a plan in plan mode. Write
  no code until the human approves.
- **After the human approves the plan**: follow its "After approval" template. Tests
  first, then code, then the docs in section 4, then `ruff`, `mypy` and `pytest`, then
  the PR with the template filled in.
- **When the human asks to check their understanding**: follow its "Understanding
  check" template. Answer only from the code, with a file and line for each claim.

If `session-loop.md` and this file disagree, this file wins. Stop, tell the human and
ask. Do not pick one silently.

## Current build target (owner's working assumption)

The owner is currently building and deploying the **Intermittent host profile on a
VirtualBox VM** (a Windows 11 computer running VirtualBox, with a RHEL-compatible 9 guest
on NAT networking, outbound only, no inbound ports except a localhost-only SSH
port-forward). This is a working assumption for guidance, **not a repo requirement**.

- **Say it out loud.** When an answer gives deployment or setup instructions, state this
  assumption at the top ("Assuming the Intermittent / VirtualBox profile"), and give the
  steps for it. The VM itself (ISO, NAT, snapshot, console) comes from the VirtualBox and
  distro docs, not from this repo.
- **Do not customize the repo for it.** Code, `deploy/system/` and the runbook stay
  platform-agnostic (roadmap amendment A1: generalize, do not fork). Host differences
  live in the instance config and in profiles, never in forks of the reference files.
  Any wish to record this setup in the repo goes through an ADR and a TODO.
- **Same security rules.** The profile never weakens a control (S1–S12). No real
  hostnames, addresses or account names are written here (S12).
- **Not another task's setting.** If the owner names a different target, follow that.

## 1. Scope of a session

- Work on **one build step of one milestone** per session. The human names it at the
  start ("M1 step 3: mirror manager"). Do not start the next step or milestone.
- Start in plan mode: read this file, the named roadmap section and any doc it points
  to, then propose the approach. Write code only after the human approves the plan.
- A milestone is finished only when its exit test passes **and** the human has traced
  one real task and explained it back. Never mark a milestone done yourself.
- If the roadmap is ambiguous, contradicts the code, or a step needs a choice it does
  not make: stop and ask. Do not guess, and do not silently "improve" the plan.

## 2. Security first (non-negotiable)

- Every security control lands in the **same PR as the test that proves it**. The PR
  names the invariant (S1–S12, `docs/security/controls.md`) it serves.
- Add or update a row in `docs/security/controls.md` for every control you add or
  change: what it is, where it is enforced, how it is tested.
- Say every security step out loud in the PR description: what it protects, from whom,
  and what would happen without it.
- **No identifying data in this repo (S12).** Never write real project names, repo
  names, hostnames, IP addresses, cloud resource IDs, account or installation IDs,
  usernames of real people, emails or phone numbers. Use the fictional fixtures:
  `example-project`, `example-repo`, `example-host`, `owner@example.com`.
  Instance values belong in `/etc/polaris/config.toml` on the host, never here.
- Never read, print, log or commit secrets. Secrets are read from files in
  `/etc/polaris/secrets/` at runtime; never from environment variables, never logged.
- `deploy/system/` holds privileged files (systemd units, polkit rules, sudoers, proxy
  allowlist, firewall, the `agent-ops` script). You may write and edit them in a PR.
  You never apply them to any host; the human applies them by hand as the admin user.
  Flag any PR that touches them in its title: `[privileged]`.
- Do not add a dependency without saying why, what it replaces, its licence and
  maintenance state. Dependencies are always the human's call.
- Do not weaken a check to make a test pass. A failing security test is a finding.
  Report it.

## 3. How code is written here

- Python 3.12, `mypy --strict`, `ruff`. Type every function.
- Raw SQL in numbered, forward-only `migrations/NNNN_name.sql`. Never edit a migration
  that has been merged; add a new one. Expand then contract: a destructive change lands
  one release after the code stops using it.
- pydantic v2 models validate every config file, job file and model output.
- Every outbound HTTP call goes through that service's one wrapper, with explicit
  timeouts.
- The orchestrator **never runs git inside an agent-controlled folder** (`work/`).
  All git runs in POLARIS's own mirrors (S3).
- Tests first: write the exit test or invariant test before the code that satisfies it.
- Tests use fictional fixtures only, and fakes for GitHub, Telegram, OpenRouter and
  systemd. The database in tests is a real throwaway PostgreSQL.

## 4. Documentation as you go

Each PR updates every doc it affects, in the same PR:

| Change | Update |
| --- | --- |
| Adds or changes a security control | `docs/security/controls.md` |
| Changes how a task, job, file or record moves | Data-flow note in the PR, and `docs/architecture/data-flow.md` |
| Makes a design choice the roadmap did not | A new `docs/adr/NNNN-title.md` (copy `docs/adr/TEMPLATE.md`) |
| Changes setup, recovery or operations | `docs/runbook.md` |
| Adds a config key | `config.example.toml`, with a comment |
| Starts, finishes or drops a piece of work | Its `docs/todo/T-NNN-*.md` file (`status`, `updated`). The roadmap is reference only: never tick its boxes |

Write for a reader who wants to understand the system fully: plain words, short
sentences, the reason behind each choice.

## 5. Git

- Branch per step: `m1/03-mirror-manager`. Small commits with clear messages.
- Open a PR using `.github/pull_request_template.md` and fill every section.
- Never push to `main`, never force-push, never merge. The human merges every PR.
- Run `ruff`, `mypy`, `pytest` and the pre-commit hook before opening the PR.

## 6. Keeping docs true (docsync)

The rules and checks are in `docs/documentation-system.md` (with its "Local amendments").
In short:

- Run `python3 scripts/docsync.py sync` after any change to Markdown or to a file a doc
  `governs`. `python3 scripts/docsync.py check` must exit 0 before you open a PR. The
  pre-commit hook and CI run it too.
- A doc flagged STALE has to be re-read against what changed. Fix it if it disagrees,
  then run `python3 scripts/docsync.py review <doc_id> --by claude-code --note "<what you
  checked>"`. The note must name every stale dependency. Never review a doc you have not
  just re-read. If you cannot tell whether it is true, set `status: draft`, write down
  what is unknown, and list the doc in the `produces` of a TODO.
- Never edit a generated file or the text between `docsync` markers, never edit
  `docs/.docsync-state.json`, never edit an accepted ADR's body, never delete an ADR
  (write a new one that supersedes it).
- **Before starting work:** run `python3 scripts/docsync.py status` and `check`, and fix
  a tree that already fails. Read the doc that owns what you will change. Find the TODO
  for the work (`docs/todo/README.md`) and, when you start, set it to `in_progress` with
  today's date in `updated`. Heed any "TODO warnings" for items that look abandoned.
- **Work is tracked in TODOs** (`docs/todo/`), created with
  `python3 scripts/docsync.py new-todo <slug> --title "..." --priority P2 --roadmap "<section>"`.
  Never delete one: set it to `dropped` and write `## Why dropped`. Never mark one `done`
  while something it produces is a `draft` or `stub`, or a produced doc has not been
  re-read and reviewed.
- A new doc needs front matter with every required key (spec section 4.2). Use
  `python3 scripts/docsync.py new-adr <slug> --title "..."` for a new ADR.
- Tell the owner every security-relevant step you take, as in section 2.

| If you change | You must also update | Why |
| --- | --- | --- |
| `scripts/docsync.py`, its hook, its CI job or its checks | `docs/documentation-system.md` and its tests, in the same PR | A checker whose docs drift is the worst drift |
| A CI workflow or the action it uses | An ADR and a `docs/security/controls.md` row; pin any action to a full commit SHA | New supply-chain surface (the owner decides) |

The registry of every document, built by the engine:

<!-- docsync:begin registry -->
| Path | doc_id | Status | Owns | Update when | Governs |
| --- | --- | --- | --- | --- | --- |
| `CLAUDE.md` | `claude-rules` | authoritative | Rules for every Claude Code session: scope, security, code style, documentation duties and git workflow | The owner changes how sessions must work, or a rule changes |  |
| `README.md` | `readme` | authoritative | The one-line description of POLARIS and the generated map of its documents | The project purpose changes (the map regenerates itself) |  |
| `docs/README.md` | `docs-index` | generated | The list of every document in the repository | Never by hand: regenerate after any document is added, renamed or retitled |  |
| `docs/adr/README.md` | `adr-index` | generated | The list of every decision record and its status | Never by hand: regenerate after any decision record changes |  |
| `docs/architecture/data-flow.md` | `data-flow` | authoritative | How tasks, jobs, files and records move, and which flows are actually built | A change alters how something moves, or a described network rule changes | `deploy/system/nftables/**`, `deploy/system/polkit/**`, `deploy/system/squid/**`, `deploy/system/systemd/**` |
| `docs/documentation-system.md` | `documentation-system` | authoritative | The rules, file formats, checks and automation of the documentation engine | Any change to scripts/docsync.py, its hooks, its CI job, or its checks | `scripts/docsync.py`, `tests/unit/test_docsync.py`, `scripts/hooks/**`, `.github/workflows/**`, `.claude/settings.json` |
| `docs/ops-agent.md` | `ops-agent` | authoritative | The format of every message the ops agent sends, with one example per verb | An agent-ops verb or the message format changes | `deploy/system/agent-ops/**`, `deploy/system/sudoers/**` |
| `docs/plan/roadmap.md` | `roadmap` | authoritative | The reference build plan: stages, steps and exit tests (frozen; progress lives in docs/todo) | The plan itself changes, or it is reconciled with the private plan |  |
| `docs/process/session-loop.md` | `session-loop` | authoritative | How each build step goes from TODO to merged PR | The review, hook or pull request process changes | `scripts/hooks/**` |
| `docs/runbook.md` | `runbook` | authoritative | How the owner sets up, hardens and recovers the host, step by step, and checks the public repository | A setup, recovery or operations step changes, or a file under deploy/system or the history scan changes | `deploy/system/**`, `scripts/scan_history.py` |
| `docs/security.md` | `security` | authoritative | The threat model, trust boundaries and secrets-handling rules at a glance; the controls log itself lives in security-controls | A new kind of secret, a new trust boundary or a change to the threat model appears |  |
| `docs/security/controls.md` | `security-controls` | authoritative | The invariants S1 to S12 and the one log of every control that enforces them | A security control is added, changed or removed | `scripts/hooks/**`, `.github/workflows/**`, `.claude/settings.json`, `.gitignore` |
| `docs/templates/private-plan.example.md` | `private-plan-template` | authoritative | What a private plan holds, as a template to copy outside the repository | The roadmap defers a new kind of detail to the private plan, or the reconcile process changes |  |
| `docs/todo/README.md` | `todo-index` | generated | The list and status counts of every TODO | Never by hand: regenerate after any TODO changes |  |
<!-- docsync:end registry -->
