---
id: T-278
title: "Flip the Windows runner at a configured share of included minutes and back monthly"
status: not_started
priority: P1
produces: [polaris/ci/runners.py, tests/unit/test_runners.py, config.example.toml]
blocked_by: [T-277]
updated: 2026-12-02
roadmap: "M4 — CI, review, repair"
---

# T-278 — Flip the Windows runner at a configured share of included minutes and back monthly

## Goal

Free minutes are not overspent.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Fake usage crosses the share → flip; month rollover → flip back.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: the reconciler flips Windows at a configured share of included minutes and back monthly
