---
id: T-383
title: "Amend the roadmap with the host capability model (A1)"
status: in_progress
priority: P2
produces: [docs/plan/roadmap.md, docs/adr/0012-host-capability-model.md, config.example.toml]
blocked_by: []
updated: 2026-12-19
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
- Owner: updates the private plan, ruled on Q1 to Q9, accepts or rejects ADR 0012, and sets "Last reconciled".

## Definition of done

- [x] The roadmap has a "Host capability model" section marked as amendment A1 with its date.
- [x] The per-timer pause or expire table covers every timer the roadmap defines.
- [x] `config.example.toml` sketches the `[host]` keys with generic, commented values.
- [x] Open questions for the owner are listed in the roadmap, with the owner's rulings.
- [x] No heading is renamed or removed, so no TODO's roadmap link breaks.
- [x] The owner has ruled on Q1 to Q9 (2026-12-16), and the rulings are written into the roadmap section.
- [ ] The owner has confirmed the details filled in to apply the rulings, and ruled on ADR 0012.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Design only: no code, no change to `deploy/system/`, no change to S1 to S12.
- Implementation TODOs per stage are not created yet; they follow ADR 0012's acceptance.
- 2026-12-16 rulings applied in a follow-up commit; the 'Where this lands' table lists the stage of each.
- 2026-12-19: owner clarified Q5 (a localhost-only forward on NAT with no relay is an allowed SSH path, `fencing = "none"`). Applied to the roadmap (Q5 row, S9 part 1, Intermittent row, details-to-confirm) and ADR 0012 (decisions 1, 11, S9 bullet; Q8 "whichever completes later"; Q9 thresholds). Awaiting owner confirmation and ADR 0012 ruling.
