---
doc_id: session-loop
title: "Working with Claude Code"
status: authoritative
owns: How each build step goes from TODO to merged PR
update_when: The review, hook or pull request process changes
depends_on: []
governs: [scripts/hooks/**]
---

# Working with Claude Code on POLARIS

How each build step goes from TODO to merged PR. The aim is a system the
owner understands completely, so the owner reviews every plan and merges every PR.

## Where Claude Code runs

Usually in a Claude Code cloud session, which works on a fresh clone of this repo. It may
also run on the owner's own machine. **Never on the POLARIS host as the admin user.**
Privileged files are written into `deploy/system/` in a PR and applied by the owner over
SSH. An agent with a sudo shell on the host could undo the controls it
is building.

## One-time setup per clone

**Cloud sessions** need nothing typed: a `SessionStart` hook in `.claude/settings.json`
runs the first command below (ADR 0030). Check it with `git config core.hooksPath`, which
must print `scripts/hooks`. If it prints nothing (for example in a session with several
repositories or a thread in a Claude Project, where repository hooks do not run), run the command yourself. The private
denylist is not copied to the cloud, so a cloud commit is checked against the generic
patterns only.

**Your own machine:**

```bash
git config core.hooksPath scripts/hooks          # S12 identity check
mkdir -p ~/.config/polaris
$EDITOR ~/.config/polaris/denylist.txt            # real names, hosts, IDs; one per line
```

The hook is tracked as executable, so no `chmod` is needed. In an older clone where you ran
`chmod +x` by hand, the pull that brings in the tracked mode may stop with "local changes would
be overwritten". Run `git -c core.fileMode=false pull` for that one pull.

The denylist lives outside the repo on purpose: it is a list of exactly the things that
must never be committed.

## Branch protection on `main`

The `protect-main` ruleset (GitHub: Settings, Rules, Rulesets) is Active on the default
branch with an empty bypass list. It requires a pull request, blocks force pushes and
blocks deletion. It requires **0 approvals** and no code owner review, because pull
requests are opened under the owner's account and an author cannot approve their own. So
it stops direct pushes to `main`; reading the diff before merging is still the owner's job.
It does not require status checks, so look at CI before you merge.

## The loop, per build step

1. **Plan** — start Claude Code in plan mode with the prompt below. Read its plan. Push
   back on anything you cannot explain.
2. **Test first** — it writes the exit or invariant test for the step, then the code.
3. **PR** — branch `mN/NN-short-name`, PR template filled in, docs updated.
4. **Review and merge** — you read the diff and the security section, run the "How to
   verify" commands, and merge. Claude Code never merges.
5. **Privileged files** — if the PR touched `deploy/system/`, apply it by hand as admin.

Every commit also runs the documentation check (`scripts/docsync.py check --staged`,
from the same hook). If it says a doc is STALE, re-read the doc and review it with a note;
the rules are in `docs/documentation-system.md` and `CLAUDE.md` section 6.

At the end of a milestone: run its exit test, then `polaris trace` one real task and
explain every handoff without notes. Anything you cannot explain is a defect; fix it
before moving on.

## Prompt templates

**Start a step**

```text
Read CLAUDE.md, run `python3 scripts/docsync.py status` and `check`, then read the TODO
<T-NNN> (docs/todo/), the roadmap section it points to, and the docs it points to.
We are doing that TODO only.
Plan mode: propose the files, the tests you will write first, the security controls
involved (with invariant numbers), and any choice the roadmap does not make.
Do not write code until I approve.
```

**After approval**

```text
Approved. Write the tests first, then the implementation. Update the docs listed in
CLAUDE.md section 4. Run ruff, mypy and pytest. Open a PR with the template filled in.
```

**Understanding check**

```text
Explain how <a task> moves through what we built so far: each file and record, who
writes it, who reads it, and what happens if the process dies at each point.
Use only what is in the code, and point to the file and line for each claim.
```

Compare its answer with your own; differences are either your gap or a bug.

## Keeping the plan in sync

The private plan (with real instance details) is the source for decisions. This repo's
`docs/plan/roadmap.md` is the generic working copy. To start your private plan, copy
`docs/templates/private-plan.example.md` outside the repo (ADR 0013) and never fill it in
inside the repo. When a decision changes, update the private plan first, then the roadmap
in a PR, with an ADR if it is a design choice.

**Staleness date.** The roadmap's first lines hold `Last reconciled with private plan:
YYYY-MM-DD`. You (not Claude Code) set it to today whenever you compare the two and
they agree. `scripts/check_roadmap.py` warns after 30 days and fails if the line is
missing or in the future.

**Roadmap boxes are frozen.** Progress is recorded in TODOs (ADR 0008), so no box is
ticked any more. The roadmap checks (ADR 0001) still run from the same hook and CI and
guard the file as it is. A ticked box would still need `(test: ...)` or `(human: ...)`
evidence, and Claude Code never adds a `human:` marker for the owner.

**Work tracking.** One file per item in `docs/todo/`, created with `docsync new-todo`.
Set it `in_progress` when you start, `done` only when what it produces exists and its
docs are reviewed, and `dropped` (with the reason) instead of deleting it. `docsync
status` warns about items in flight for more than 30 days.
