---
id: T-109
title: "Write result.json and rename DONE last"
status: not_started
priority: P0
produces: [polaris/executor/runner.py, tests/unit/test_runner.py]
blocked_by: [T-108]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-109 — Write result.json and rename DONE last

## Goal

Collect can trust that `DONE` means every output file is complete.

## Who does it

**AI only**

Code and tests in a PR, proven by unit or integration tests with fakes and a throwaway database; no secret, host or account.

## Definition of done

- [ ] `DONE` appears only after `result.json` and the bundle are fsynced (test).
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: write `result.json`; rename `DONE` last.
