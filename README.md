---
doc_id: readme
title: "POLARIS"
status: authoritative
owns: The one-line description of POLARIS and the generated map of its documents
update_when: The project purpose changes (the map regenerates itself)
depends_on: []
---

# POLARIS
Autonomous dev orchestrator that moves software projects toward a long-term vision through research, planning, implementation, testing, and delivery.

## Documentation map

Built from each document's front matter. Do not edit between the markers.

<!-- docsync:begin doc-map -->
- [CLAUDE.md: working rules](CLAUDE.md): Rules for every Claude Code session: scope, security, code style, documentation duties and git workflow
- [Data flow](docs/architecture/data-flow.md): How tasks, jobs, files and records move, and which flows are actually built
- [Keystone: documentation system specification](docs/documentation-system.md): The rules, file formats, checks and automation of the documentation engine
- [Ops agent messages](docs/ops-agent.md): The format of every message the ops agent sends, with one example per verb
- [Private plan template](docs/templates/private-plan.example.md): What a private plan holds, as a template to copy outside the repository
- [POLARIS build roadmap](docs/plan/roadmap.md): The reference build plan: stages, steps and exit tests (frozen; progress lives in docs/todo)
- [Runbook](docs/runbook.md): How the owner sets up, hardens and recovers the host, step by step, and checks the public repository
- [Security overview](docs/security.md): The threat model, trust boundaries and secrets-handling rules at a glance; the controls log itself lives in security-controls
- [Security controls register](docs/security/controls.md): The invariants S1 to S12 and the one log of every control that enforces them
- [Working with Claude Code](docs/process/session-loop.md): How each build step goes from TODO to merged PR
<!-- docsync:end doc-map -->
