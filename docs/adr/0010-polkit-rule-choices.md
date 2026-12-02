# 0010 — Polkit rule: who, what, which units, and how it falls through

- Status: proposed
- Date: 2026-12-02
- Roadmap step: M0, "Egress proxy and job unit", fourth item (polkit rule); build step `m0/06-polkit`; TODO T-055

## Context

The roadmap says: "polkit rule: `polaris` may start/stop only `polaris-job@*.service`". It does
not say how the instance name is matched, what the rule answers when it does not match, how
the user is identified, or how the rule is tested. ADR 0009 left one follow-up for this step:
an instance name of `.` may widen the job unit's writable folder (`ReadWritePaths=/srv/polaris/jobs/%i`),
so the rule should match a strict job-ID pattern, not `polaris-job@*`. The rule is the only thing
that lets a non-root account ask systemd to do anything, so what it refuses matters more than what
it allows. The owner chose the pattern and the test engine; the other choices below are the most
restrictive option that works.

## Decision

| Choice the roadmap did not make | Decision |
| --- | --- |
| Instance pattern | `^polaris-job@[a-z0-9][a-z0-9-]{0,63}\.service$`, anchored, no flags. The instance (the job ID) is 1 to 64 characters of `a-z`, `0-9` and `-`, and must not start with `-`. This is **narrower than the roadmap's `*`** on purpose (owner's choice). |
| Answer when it does not match | `return null` ("no decision"), never an explicit NO and never an authentication prompt. polkit then uses its default for the action. The rule only ever returns `polkit.Result.YES` (once) or `null`. |
| User | Exact name: `subject.user !== "polaris"` returns null. No group test, no UID, no `subject.local` or `subject.active` (a service account has no login session, so those would never be true). |
| Action | Exact ID `org.freedesktop.systemd1.manage-units` only. Enabling, masking and reloading the manager are other action IDs and are not touched. |
| Verbs | Exactly `start` and `stop`. Not restart, reload, kill, try-restart, reload-or-restart or freeze. The restart of `polaris.service` is a later extension (T-056, blocked by T-141). |
| Missing or odd details | `unit` and `verb` must both be strings (from `action.lookup()`), else null. The whole check sits in a `try`/`catch` that returns null, so a lookup that throws, or a detail that is absent, can never produce YES. |
| Language | Plain ES5 only (no `let`, `const`, arrow functions, template strings, `startsWith`, `includes`), because the engine polkitd uses on the host may differ from the one the tests use. A static test bans newer syntax. |
| File | `/etc/polkit-1/rules.d/50-polaris-jobs.rules`, `root:root`, mode 0644. `polaris` can read it, not change it. The folder's own owner and mode are left as the distribution ships them. |
| Test | A static test pins every literal in the file. An executed test (`PolkitRuleExecTest`) runs the rule in Node against fake `action` and `subject` objects: allowed requests, a mutation sweep that changes one field at a time (user, action, verb, unit, including non-string and look-alike values), and two guard tests that widen the rule and expect the matrix to fail. Node is already installed on the build machine used for this step; no package is added. The CI runner is believed to have it too, which is not verified until the first CI run (if it is missing, a workflow change needs its own ADR and the owner's approval). |

## Alternatives considered

| Option | Why not |
| --- | --- |
| Match `polaris-job@*.service` as the roadmap writes it | Accepts `.`, `..`-like and odd names. ADR 0009 shows a `.` instance may widen the writable mount to all of `/srv/polaris/jobs`. The executor should only make strict IDs, so the rule costs nothing to narrow, and a second layer is cheap. |
| Return `polkit.Result.NO` for everything that does not match | Overrides any rule the admin adds later on purpose, in a later file. Also hides the fall-through that the host's own default already gives. A silent default is the smaller, more conventional rule. Cost: we rely on the stock default staying "authenticate"; the runbook check A shows it. |
| Test only by reading the file (static text checks) | Proves the shape, not the logic. A wrong regex or a wrong `if` would pass. |
| QuickJS or Duktape as the test engine | Needs a package in the CI workflow, which per `CLAUDE.md` is its own ADR and a controls row. Not installed on the build machine here. |
| Match the user by group (for example `polaris-job`) | `claude-svc` is in `polaris-job`. A group match would let the agent start units. |
| Match a list of unit names, one per job | The rule file would have to change on every job. |
| `subject.isInGroup`, `subject.local`, `subject.active` | A `nologin` service account has no active local session; the checks would never pass, or would invite a broader fallback. |
| `unit.indexOf("polaris-job@") === 0` | A prefix test accepts a dotted instance such as `..` and a drop-in folder name ending in `.service.d`. |

## Security impact

S1 and S11. The orchestrator's only systemd power becomes: start or stop a job unit with a
strict ID. A buggy or compromised orchestrator cannot start any other unit, cannot restart or
reload, and cannot use a malformed unit name to widen a job's writable folder. The agent
(`claude-svc`) is not given anything: the rule names `polaris` only. The literal text of S11 is about
the `ops-agent` and its sudoers lines; this rule is the "who may start units" half of the privilege
boundary and is not the sudoers half.

What this does **not** prove, said plainly:

- **polkit's engine on the host is not Node.** The tests run the rule in Node. Plain ES5 and a
  syntax-ban test reduce the gap, but only a run on the host (T-057, runbook step 14) shows polkitd
  loads and applies the file.
- **`unit` and `verb` details.** From memory, the RHEL 9 systemd passes both with the `manage-units`
  action. This is not verified here. If it did not, the legitimate start would be refused (fail
  closed) and runbook check B would show it. No version is claimed in the repo as fact.
- **The default answer.** Refusal for `polaris` outside a session rests on polkit's stock default for
  `manage-units` and on there being no authentication agent. Runbook check A shows that non-matching
  requests get a non-zero answer on the real host.
- **The executor and the runner must agree with the pattern.** The job ID must be generated in this
  form (T-102, T-103). If the executor makes an ID outside it, the start is refused, which is a safe
  failure. A pattern change is a `[privileged]` PR.
- **Other rules.** An admin-added rule that says YES for `polaris` is outside this file's control.
  The runbook's "Final check" re-runs the checks after changes.

## Consequences

Easier: one short file the owner can read in a minute, every refusal returns the same `null`, and
a test that fails if the pattern, user, action or verbs change. Harder: the job-ID format is now
fixed by a privileged file (lowercase letters, digits and hyphens, at most 64 characters); a job ID
with an underscore, a dot or capital letters needs a `[privileged]` PR and this ADR revisited.
Revisit when T-103 defines the job ID, when T-056 adds the restart of `polaris.service`, if the host
shows `unit` or `verb` missing, or if a different test engine is wanted. This resolves the polkit half
of ADR 0009's second follow-up; the executor and runner half stays with M1.
