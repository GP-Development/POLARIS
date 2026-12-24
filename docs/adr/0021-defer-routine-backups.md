# 0021 — Defer the backup bucket until backups are built

- Status: proposed
- Date: 2026-12-24
- Roadmap step: Stage P, the backup bucket line (T-020 to T-022)

## Context

The roadmap asks for a backup bucket, with a lifecycle rule and a create-only policy,
before M0 starts. The job that would write to it is built in M2 (step 10). Nothing uses
the bucket before then. The owner does not want routine backups for now.

## Decision

- Owner ruling, 2026-12-24: T-020, T-021 and T-022 are deferred. They stay `not_started`,
  not `dropped`.
- T-029 (Stage P sign-off) no longer waits for them.
- The `age` key pair tasks (T-023, T-024) are not deferred.
- The backup tasks in M2 (T-174, T-175) stay blocked by the Stage P tasks they name.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Create the bucket now, as the roadmap says | A cloud account and a credential to look after, with nothing writing to it. |
| Drop T-020 to T-022 | The roadmap still wants backups and a restore drill in M2. |
| Set the three tasks `blocked` | Nothing blocks them. The owner chose to wait. |

## Security impact

No control in `docs/security/controls.md` changes, and no invariant from S1 to S12 is
weakened. No bucket credential exists, so none can leak. What is lost is recovery: there
is no copy of the database or instance config off the host. A host snapshot taken on the
same computer is lost with that computer.

## Consequences

If the host's disk or the computer under it fails, the state on the host is gone and the
host is rebuilt from the repository and the password manager. Revisit before the host
holds task history the owner would miss, and no later than T-175.
