---
id: T-077
title: "Write the tests/invariants/m0.sh harness"
status: done
priority: P0
produces: [tests/invariants/m0.sh, tests/unit/test_repo_hygiene.py]
blocked_by: [T-029]
updated: 2026-12-27
roadmap: "M0 — Hardening / Exit test"
---

# T-077 — Write the tests/invariants/m0.sh harness

## Goal

One script runs every M0 invariant check as admin, switching into each user, and reports pass or fail.

## Who does it

**Both**

The script is repo work; it can only run on the real host as admin.

- Claude Code: writes the harness.
- Owner: runs it on the host (see the run TODO).

## Definition of done

- [x] The script is shellcheck-clean and prints one line per invariant.
- [x] `tests/invariants/m0.sh` is removed from PLANNED in `test_repo_hygiene.py`.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [x] Every path in `produces` exists and none is a `stub` or `draft`.
- [x] Every doc in `produces` has been re-read and reviewed.
- [x] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: `tests/invariants/m0.sh`, run as admin, switching into each user
- 2026-12-25: The harness and its tests are in this PR. shellcheck, ruff, mypy --strict and pytest pass locally.
- 2026-12-27: Closed. Evidence: PR #37, commit 199f263 (merged); `shellcheck` 0.9.0 is clean; `report` prints one line per invariant; `PLANNED` in `test_repo_hygiene.py` is empty. The test-first box is left unticked: script and tests arrived in one commit, so the order cannot be shown. The owner waived that item on 2026-12-27. `ruff`, `mypy --strict` and `unittest` passed on 2026-12-27 (CI runs the unit tests, not `ruff` or `mypy`).
