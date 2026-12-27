---
doc_id: docs-index
title: Documentation index
status: generated
owns: The list of every document in the repository
update_when: Never by hand: regenerate after any document is added, renamed or retitled
depends_on: []
generated_by: scripts/docsync.py
---

<!-- GENERATED FILE — DO NOT EDIT. Regenerate: python3 scripts/docsync.py sync
     Source of truth: front matter of every document -->

# Documentation index

Every document in the repository, built from each file's front matter. To add a document, give it front matter and run the sync command above. Decision records are listed in [adr/README.md](adr/README.md).

| Doc | doc_id | Status | Owns |
| --- | --- | --- | --- |
| [CLAUDE.md](../CLAUDE.md) | `claude-rules` | authoritative | Rules for every Claude Code session: scope, security, code style, documentation duties and git workflow |
| [README.md](../README.md) | `readme` | authoritative | The one-line description of POLARIS and the generated map of its documents |
| [docs/README.md](README.md) | `docs-index` | generated | The list of every document in the repository |
| [docs/adr/README.md](adr/README.md) | `adr-index` | generated | The list of every decision record and its status |
| [docs/architecture/data-flow.md](architecture/data-flow.md) | `data-flow` | authoritative | How tasks, jobs, files and records move, and which flows are actually built |
| [docs/documentation-system.md](documentation-system.md) | `documentation-system` | authoritative | The rules, file formats, checks and automation of the documentation engine |
| [docs/ops-agent.md](ops-agent.md) | `ops-agent` | authoritative | The format of every message the ops agent sends, with one example per verb |
| [docs/plan/roadmap.md](plan/roadmap.md) | `roadmap` | authoritative | The reference build plan: stages, steps and exit tests (frozen; progress lives in docs/todo) |
| [docs/process/session-loop.md](process/session-loop.md) | `session-loop` | authoritative | How each build step goes from TODO to merged PR |
| [docs/runbook.md](runbook.md) | `runbook` | authoritative | How the owner sets up, hardens and recovers the host, step by step, and checks the public repository |
| [docs/security.md](security.md) | `security` | authoritative | The threat model, trust boundaries and secrets-handling rules at a glance; the controls log itself lives in security-controls |
| [docs/security/controls.md](security/controls.md) | `security-controls` | authoritative | The invariants S1 to S12 and the one log of every control that enforces them |
| [docs/templates/private-plan.example.md](templates/private-plan.example.md) | `private-plan-template` | authoritative | What a private plan holds, as a template to copy outside the repository |
| [docs/todo/README.md](todo/README.md) | `todo-index` | generated | The list and status counts of every TODO |
