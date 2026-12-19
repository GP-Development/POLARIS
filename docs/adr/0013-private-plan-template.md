# 0013 — Private-plan template in the repo, filled-in copy outside it

- Status: accepted
- Date: 2026-12-19
- Roadmap step: none (process; TODO T-384)

## Context

`docs/process/session-loop.md` says a private plan, with real instance details, is the
source for decisions, and that the roadmap is its generic copy. The roadmap carries a
"Last reconciled with private plan" date that the owner sets. Nothing in the repo says what
a private plan holds, so the date is easy to set without anything to compare against. The
private plan cannot live in the repo: it holds real names, hosts and account details, and
S12 forbids them here (the repo is meant to be published, T-361). Constraints: S12; the
owner writes the real plan; Claude Code never holds real instance values;
`config.example.toml` already templates the instance config keys.

## Decision

1. **A template in the repo.** `docs/templates/private-plan.example.md` has headings,
   prompts and fictional values only (`example-host`, `owner@example.com`). It says in its
   first lines to copy it outside the repository.
2. **The filled-in copy lives outside the repo.** The owner keeps it in a password manager
   or private notes app. It is never read, written or held by Claude Code.
3. **Ignore a filled-in copy anyway.** `.gitignore` gets `private-plan.*` and
   `!private-plan.example.md`, so a copy dropped inside the repo is not staged. This is a
   backstop, not the control: the control is keeping the copy outside.
4. **No duplication.** The template points to `config.example.toml` for config keys and
   holds only what has no other home: credential locations, rulings and decisions,
   out-of-band stops, recovery, and a reconciliation log.
5. **The owner still sets the date.** The template cannot check that the plan and the
   roadmap agree. Only the owner can, and the date records that they did.

## Alternatives considered

| Option | Why not |
| --- | --- |
| No template; describe the plan in prose only | The owner did not know whether they had a private plan. A prose description is easy to skim past; a copyable file is not. |
| Template in `docs/plan/` | That folder holds the frozen roadmap, and headings there are linked by TODOs. A new `docs/templates/` folder keeps the roles apart. |
| Keep the real plan in the repo, encrypted | Adds a key to manage and a way to leak by mistake, for no gain over a password manager. |
| A check that the plan and roadmap agree | The plan is private, so no check in the repo can read it. |
| Skip the `.gitignore` entry | One mistaken in-place fill-in would stage real values. A pattern costs one line and one test. |

## Security impact

Touches S12 (no identifying data in the repo). The risk it reduces: the owner fills in the
template in place and commits real values. Controls: the template says to copy it out; the
`.gitignore` pattern stops a copy named `private-plan.*` from being staged;
`tests/unit/test_repo_hygiene.py::PrivatePlanTemplateTest` proves the pattern, that the
template is not ignored, and that the template holds only fixture emails and documentation
addresses. The pre-commit hook and the local denylist (T-027, T-028) also catch real
values, once the owner sets them up. Not provable by CI: that the owner keeps the filled-in
copy outside the repo. A file with another name is not covered by the pattern.

## Consequences

- Easier: the "Last reconciled" date has something to stand on, and a new owner sees what
  to record.
- Harder: one more document to keep true. The template must follow changes in what the
  roadmap defers to the private plan, and `session-loop` points to it.
- Revisit if the template grows long or drifts from the roadmap, or if the repo gains a
  secrets-aware tool that makes a pattern unnecessary.
