# Security controls register

Every security control in POLARIS has a row here: what it is, where it is enforced,
and the test that proves it. A PR that adds or changes a control updates this file in
the same PR. A control without a test is a defect.

## Invariants

| # | Invariant | First passes | Test | Reruns |
| --- | --- | --- | --- | --- |
| S1 | The coding agent holds no GitHub credential | M0 | As a job unit, reading `/etc/polaris/secrets/*` fails | Every deploy |
| S2 | The agent reaches only allowlisted hosts | M0 | From a job unit, a non-allowlisted host and a raw IP fail; the model API succeeds | Every deploy |
| S3 | The orchestrator never runs git in agent-controlled folders | M1 | A hook planted in `work/.git/hooks` never runs; static check for subprocess `cwd` under the jobs dir | CI |
| S4 | Nothing reaches GitHub without collect-time verification | M1 | Publish without a verification record is refused; a planted `sk-ant-` string is rejected | CI + weekly canary |
| S5 | POLARIS repo changes merge only with the owner's approval | M1 (code), M7 (repo) | The merge function refuses the POLARIS repo; a bot PR stays unmerged | CI |
| S6 | Protected paths need owner review | M0 | `policy.yml` fails on a protected-path change; the merge function refuses | CI |
| S7 | The bot cannot change workflows or fake checks | M0 | With the App token, a push to `.github/workflows/` and a check-run POST are refused | Weekly |
| S8 | Only the owner can approve or command | M3 | A message from another account is ignored; a replayed or expired token is refused | CI (fake Telegram) |
| S9 | No inbound ports beyond SSH | M0 | External port scan shows only 22/tcp | Weekly |
| S10 | Kill switches work without the agent's cooperation | M3 | `/stop` and `/emergency-stop` mid-job | Monthly drill |
| S11 | The ops agent runs only the fixed `agent-ops` verbs | M0 | `sudo -l` lists only the verbs; other arguments are refused | Every deploy |
| S12 | The repo holds no project-specific or identifying data | M1 | Planted name and email rejected at collect; the pre-commit hook blocks them | CI + pre-publish scan |

## Controls

Add one row per control as it is built. Keep rows short; link to code and tests.

| Control | Invariant(s) | Enforced by (file or setting) | Test | Added in |
| --- | --- | --- | --- | --- |
| Pre-commit identity check | S12 | `scripts/hooks/pre-commit` + local denylist outside the repo | Commit a fixture email; the commit is blocked | Repo setup |
| Claude Code permission rules | S1, S12 (defence in depth) | `.claude/settings.json` | Ask Claude Code to read `~/.ssh`; it is refused | Repo setup |
| Human-merge only, PR template | S5 | Repo process; ruleset from M0 | Bot PR cannot merge without approval | Repo setup |
| Roadmap evidence check (process integrity; not one of S1–S12) | none; supports S5 review by keeping progress claims honest | `scripts/check_roadmap.py`, run by `scripts/hooks/pre-commit` and `.github/workflows/roadmap-check.yml`; read-only, no code execution, path containment | `tests/unit/test_check_roadmap.py`: `..`, absolute path and symlink escape rejected | Process step, ADR 0001 |

Note: Claude Code permission rules and `CLAUDE.md` reduce mistakes. They are not the
security boundary. The boundaries are Unix users, systemd limits, the egress proxy,
GitHub permissions and the checks above.
