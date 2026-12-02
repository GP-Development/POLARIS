---
id: T-125
title: "Wire polaris run TASK-n end to end"
status: not_started
priority: P0
produces: [polaris/cli.py, tests/integration/test_run.py]
blocked_by: [T-123, T-102]
updated: 2026-12-02
roadmap: "M1 — One job, by hand / Build order"
---

# T-125 — Wire polaris run TASK-n end to end

## Goal

One command runs prepare, launch, collect, verify, push and open-PR once.

## Who does it

**AI only**

Code and tests with fakes; typer is a dependency the owner approves in the skeleton TODO.

## Definition of done

- [ ] An integration test with fakes goes from task to PR.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: M1 intro: `polaris run TASK-1` runs prepare, launch, collect, verify, push and open-PR once.
