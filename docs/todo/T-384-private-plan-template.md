---
id: T-384
title: "Add a private-plan template and record the decision in an ADR"
status: in_progress
priority: P2
produces: [docs/adr/0013-private-plan-template.md, docs/templates/private-plan.example.md, docs/security/controls.md, docs/process/session-loop.md]
blocked_by: []
updated: 2026-12-19
roadmap: none
---

# T-384 — Add a private-plan template and record the decision in an ADR

## Goal

The owner can see what a private plan holds, and copy a template of it outside the repo, so the roadmap's "Last reconciled with private plan" date means something. The template carries headings and fictional placeholders only.

## Who does it

**Both**

The template and the ADR are design choices that the roadmap does not make, and every new doc is the owner's call (CLAUDE.md sections 2 and 4).

- Claude Code: proposes the plan, then writes the ADR, the template, the `.gitignore` entry, the controls row, its test and the `session-loop` pointer.
- Owner: approves the plan, accepts or rejects the ADR, writes the real private plan outside the repo, and sets the "Last reconciled" date.

## Definition of done

- [x] An ADR records the decision (template in the repo, filled-in copy outside it) and its security impact (S12).
- [x] A template exists with headings, prompts and fictional values only, and says it must be copied outside the repo.
- [x] `.gitignore` stops a filled-in copy dropped in the repo from being committed, and a test shows the pattern exists.
- [x] `docs/security/controls.md` has a row for that control naming S12 and its test.
- [x] `docs/process/session-loop.md` points to the template under "Keeping the plan in sync".
- [x] The template points to `config.example.toml` for config keys and does not repeat them.
- [x] The test was written first and failed before the change; `ruff`, `mypy` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes
- Agreed with the owner 2026-12-19: do it after PR 14 merged, as one PR with this TODO and the ADR.
- Plan first: no files other than this TODO are written until the owner approves the plan. `produces` is filled in once the paths are agreed.
- The owner writes the real private plan; Claude Code never holds real instance values.
