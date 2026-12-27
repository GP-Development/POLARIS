---
id: T-038
title: "Correct the roadmap's automatic-updates box to match ADR 0004"
status: done
priority: P1
produces: [docs/plan/roadmap.md]
blocked_by: []
updated: 2026-12-27
roadmap: "M0 — Hardening / Host and users"
---

# T-038 — Correct the roadmap's automatic-updates box to match ADR 0004

## Goal

The roadmap stops saying 'Automatic security updates' where the accepted decision is by-hand updates.

## Who does it

**Both**

The roadmap is frozen and changes only after the private plan does; setting the reconcile date is the owner's (session-loop, 'Keeping the plan in sync').

- Claude Code: edits the box text in its own PR.
- Owner: updates the private plan first, then sets 'Last reconciled'.

## Definition of done

- [x] The box text matches ADR 0004 (by hand) and points at the idle-gated follow-up.
- [x] No heading changes, so no TODO's roadmap link breaks.
- [ ] The owner updated the private plan first and set the reconcile date.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Automatic security updates (roadmap correction)
- Owner decision 2026-12-02: the roadmap box changes to match ADR 0004 (Q1). Not done in the TODO-creation PR because that session was told not to edit the roadmap.
- 2026-12-27: Checked and kept `in_review`. PR #8 is merged. Open: the owner to confirm the private plan was updated first; `roadmap.md` has changed since its last docsync review.
- 2026-12-27: the owner set 'Last reconciled' to 2026-12-27 and reported the private plan
  compared. **The item "updated the private plan first" was not met** and stays unticked: the
  owner began filling in the private plan on 2026-12-27, after the roadmap box had changed.
  Closed on that basis. Claude Code did not see the private plan.
