---
id: T-380
title: "Schedule the weekly canary and alert the owner on anything but a rejection"
status: not_started
priority: P0
produces: [deploy/system/systemd/polaris-canary.timer, polaris/core/canary.py, tests/unit/test_canary.py]
blocked_by: [T-379, T-217]
updated: 2026-12-02
roadmap: "Security test matrix"
---

# T-380 — Schedule the weekly canary and alert the owner on anything but a rejection

## Goal

A weakened control is noticed within a week.

## Who does it

**Both**

It runs on the host on a timer and alerts through Telegram.

- Claude Code: writes the timer and alert code.
- Owner: installs the timer.

## Definition of done

- [ ] Any non-rejection sends an alert (test with fakes).
- [ ] The owner has installed the timer.
- [ ] The PR touching `deploy/system/` carries `[privileged]` in its title; nothing is applied to a host by Claude Code.
- [ ] The test was written first and failed before the change; `ruff`, `mypy --strict` and the unit tests pass.
- [ ] Every path in `produces` exists and none is a `stub` or `draft`.
- [ ] Every doc in `produces` has been re-read and reviewed.
- [ ] `python3 scripts/docsync.py check` passes.

## Notes

- Roadmap line covered: anything other than a rejection alerts the owner.
