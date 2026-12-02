# CLAUDE.md — working rules for this repository

POLARIS is a single-writer control loop that turns approved tasks into verified,
reviewed pull requests. The build plan is `docs/plan/roadmap.md`. These rules apply
to every session, whatever the task.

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
| Completes a roadmap checkbox | Tick it in `docs/plan/roadmap.md` |

Write for a reader who wants to understand the system fully: plain words, short
sentences, the reason behind each choice.

## 5. Git

- Branch per step: `m1/03-mirror-manager`. Small commits with clear messages.
- Open a PR using `.github/pull_request_template.md` and fill every section.
- Never push to `main`, never force-push, never merge. The human merges every PR.
- Run `ruff`, `mypy`, `pytest` and the pre-commit hook before opening the PR.
