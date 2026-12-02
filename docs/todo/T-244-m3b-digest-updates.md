---
id: T-244
title: "Report pending security updates in the nightly digest"
status: not_started
priority: P1
produces: [polaris/ai/nightly.py, tests/unit/test_nightly.py]
blocked_by: [T-241]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-244 — Report pending security updates in the nightly digest

## Goal

The owner is reminded every night of security updates waiting to be applied by hand.

## Who does it

**Both**

The code is repo work; only the owner can confirm the digest on the host matches what dnf reports.

- Claude Code: writes the report section.
- Owner: checks it against the host once.

## Definition of done

- [ ] The digest lists pending security updates, marking critical ones (fixture dnf output in tests).
- [ ] Reading the list needs no root and runs no update.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: (owner decision Q1: digest reports pending updates)
- Owner decision 2026-12-02: the nightly digest reports pending security updates (Q1).
