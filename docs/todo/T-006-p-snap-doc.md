---
id: T-006
title: "Write the runbook step for the clean-boot snapshot"
status: done
priority: P0
produces: [docs/runbook.md]
blocked_by: []
updated: 2026-12-24
roadmap: "Stage P — Prepare (no code)"
---

# T-006 — Write the runbook step for the clean-boot snapshot

## Goal

The owner has a tested, provider-neutral procedure for the rollback snapshot.

## Who does it

**Both**

The text is repo work, but only the owner can judge that it fits their provider.

- Claude Code: wrote runbook Step 1.
- Owner: checks it against the provider and uses it.

## Definition of done

- [x] Runbook Step 1 says what, why, how to verify and how to roll back.
- [x] The owner has read it against their provider.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Snapshot the clean host boot volume as the rollback point before hardening.
- Exists in the repo (merged in PR 2, M0 step 1): `docs/runbook.md` Step 1 (snapshot of the clean boot disk) and its structure tests in `tests/unit/test_runbook_structure.py`. The owner still has to verify: that the steps work with the provider's console or CLI and that the snapshot can be restored. Do not mark done until the owner has applied it on the host (see the TODO for taking the snapshot).
- The host action is tracked in T-007 (Human required).
- 2026-12-24: the owner reported this complete. The boxes rest on that report; Claude Code did not verify it.
