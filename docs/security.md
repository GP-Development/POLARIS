---
doc_id: security
title: "Security overview"
status: authoritative
owns: The threat model, trust boundaries and secrets-handling rules at a glance; the controls log itself lives in security-controls
update_when: A new kind of secret, a new trust boundary or a change to the threat model appears
depends_on: []
---

# Security overview

This page is the short map. It links to the places that hold the detail, and it does not
copy them: the invariants S1 to S12 and every control live in
[the controls register](security/controls.md), the design lives in
[the roadmap](plan/roadmap.md), and what is actually built is in
[the data-flow note](architecture/data-flow.md).

## Threat model

**Worth protecting:** the credentials POLARIS holds (GitHub App key, model API key,
Telegram token), the repositories it works on, the host it runs on, and the owner's
ability to approve and stop everything.

**From whom:**

- *The coding agent itself.* It runs untrusted: a prompt hidden in a repository or task
  could steer it. So it holds no GitHub credential, reaches only an allowlisted proxy, and
  never gets to run git where the orchestrator does (S1, S2, S3).
- *Outsiders on the internet.* No inbound port beyond SSH (S9); only the owner can command
  or approve (S8).
- *Our own mistakes,* including Claude Code's. Every change is a reviewed pull request the
  owner merges (S5), and no identifying data may enter the repo (S12).

**Out of scope for now:** a compromised owner account or admin shell, and the hosting,
GitHub and model providers themselves.

## Trust boundaries

Untrusted input enters at: task text, the contents of managed repositories, everything the
agent writes (its job folder and results), model output, and any chat message. Each is
validated or rejected before it is used (roadmap, "Build approach"; S4, S8).

Privilege changes at: the agent user to the orchestrator (collect-time verification, S4),
the orchestrator to GitHub (a short-lived token held in memory), and the owner's admin
shell to the host (privileged files are applied by hand, never by an agent; the ops agent
runs only fixed verbs, S11). The one network path built so far is in the data-flow note.

**The ops agent is an AI, so it is not trusted.** It reads logs, and text there can try to
steer it. What it can do as root is a fixed list (ADR 0023). Its ordinary shell and its
outbound network are not limited yet, so it must not be given access to any secret.

**Planned, not built (roadmap amendment A1, ADR 0012 proposed).** Two more boundaries
appear on some host profiles. A host OS that serves a local model sits outside POLARIS's
control: only the orchestrator calls it, the agent can never reach it (S2), and what is
sent there counts as leaving the VM. An always-on relay that carries the SSH tunnel and
holds the fencing epoch can reach the host's SSH port and can block publishing (it fails
closed), so key-only SSH still carries the protection (S9).

## Secrets handling

- POLARIS's own secrets live in files under `/etc/polaris/secrets/` on the host. They are
  never read from environment variables, never logged, and never in this repo.
- One secret lives elsewhere: the agent's model login, made in runbook step 16 and kept by
  Claude Code in `/var/lib/claude-svc/.claude/.credentials.json` (mode 0600, owner
  `claude-svc`, ADR 0022). The agent can read its own login. VM snapshots hold it. To
  remove it, use step 16's Undo, and end the session in your Claude account settings if
  it may have leaked.
- The repo keeps them out in layers: `.gitignore` blocks env files, the pre-commit
  identity check (S12) and the docsync secret scan block patterns of tokens and keys, and
  Claude Code is denied reads of the secrets folder and `.env*` files (defence in depth,
  not the boundary).
- **Rotation is not written down yet.** Each secret's rotation steps will be added to the
  runbook in the step that creates that secret. Until then, a secret that reaches a commit
  or a log is treated as leaked: remove it, rotate it at its provider, and record the
  incident in the controls register. Removing it from git history does not un-leak it.

## Security controls log

The log is [the controls register](security/controls.md), the single home for every
control, with the file that enforces it and the test that proves it. A PR that adds,
changes or removes a control updates that file in the same PR. Do not copy rows here.
