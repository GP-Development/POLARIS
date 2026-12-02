---
id: T-242
title: "Open doc-update PRs from the nightly review"
status: not_started
priority: P1
produces: [polaris/ai/nightly.py, tests/unit/test_nightly.py]
blocked_by: [T-234]
updated: 2026-12-02
roadmap: "M3b — PM layer"
---

# T-242 — Open doc-update PRs from the nightly review

## Goal

The nightly review produces doc-update PRs.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] Tested with a fake PM and fake GitHub/Telegram.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: Nightly review — doc-update PRs
