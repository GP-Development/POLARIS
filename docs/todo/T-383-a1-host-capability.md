---
id: T-383
title: "Amend the roadmap with the host capability model (A1)"
status: in_review
priority: P2
produces: [docs/plan/roadmap.md, docs/adr/0012-host-capability-model.md, config.example.toml]
blocked_by: []
updated: 2026-12-17
roadmap: "Host capability model (amendment A1, 2026-12-17)"
---

# T-383 — Amend the roadmap with the host capability model (A1)

## Goal

The roadmap describes a host capability model, so POLARIS can run on host profiles other
than the always-on cloud VM, and stays correct across any host-off gap, without changing
S1 to S12 or the stage order.

## Who does it

**Both**

The roadmap changes only after the private plan does, and the open questions are design
choices only the owner can make (session-loop, "Keeping the plan in sync").

- Claude Code: writes the amendment, ADR 0012 (proposed) and the config sketch in a PR.
- Owner: updates the private plan, answers open questions Q1 to Q9, accepts or rejects ADR 0012, and sets "Last reconciled".

## Definition of done

- [x] The roadmap has a "Host capability model" section marked as amendment A1 with its date.
- [x] The per-timer pause or expire table covers every timer the roadmap defines.
- [x] `config.example.toml` sketches the `[host]` keys with generic, commented values.
- [x] Open questions for the owner are listed in the roadmap.
- [x] No heading is renamed or removed, so no TODO's roadmap link breaks.
- [ ] The owner has answered Q1 and ruled on ADR 0012.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Design only: no code, no change to `deploy/system/`, no change to S1 to S12.
- Implementation TODOs per stage are not created yet; they follow the owner's answers.
