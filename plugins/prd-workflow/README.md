# prd-workflow

The PRD-to-merge workflow, packaged as a Claude Code plugin. Two routes start
from a `deep-grill` consensus:

```
PRD flow:     deep-grill → to-prd → to-prd-tasks → work-on-prd
Single flow:  deep-grill → to-task → work-on-task
After either: manual-qa → triage
```

`work-on-prd` runs a PRD as a loop and spawns the `prd-worker` agent per child
issue. When the adapter's `## Verify ladder` has a bullet that starts with
`**End of run`, that rung runs once on the finished branch, and not per child;
without the bullet there is no such step. `to-task` publishes one self-contained
`[TASK]` issue; `work-on-task` implements one task — a `to-task` issue or a PRD
child — behind a readiness gate, and runs the same rung before its commit. Both
task writers share one body shape, `skills/references/task-body.md`.
When the grill worked from a design brief, the task also carries the brief's
fidelity ledger rows as build instructions and a screenshot-pair verify
checklist, and `work-on-task` runs its evidence gate and per-ledger-row
self-audit.

`manual-qa` and `triage` close the loop from the other end. `manual-qa`
**composes** the pass on demand from what actually landed on the run's branch —
the diff, the commits and their `(#N)` attribution — as a short list of flows,
then drives it one flow at a time, taking one verdict per flow and posting a
`### [FINDING]` comment for each failure to a disposable, per-run `[FINDINGS]`
issue — never to the PR. The loop posts no QA comment for it to read. `triage`
then takes those findings and promotes the survivors
back into cold-runnable children that `work-on-prd` picks up with no new
machinery. Both lived in the `lk` plugin until they didn't — `lk` is the skills
that talk to the user and the codebase, and a skill that files GitHub issues was
never one of those.

## Install

```
/plugin install prd-workflow --marketplace LiamKlyneker/skills
```

## Layout

```
plugins/prd-workflow/
  .claude-plugin/plugin.json
  _shared -> ../../_shared             # symlink, see below
  skills/
    _shared -> ../../../_shared        # symlink, see below
    to-prd/  to-prd-tasks/  work-on-prd/  # the PRD route
    to-task/  work-on-task/            # the single-task route, fidelity-ledger aware
    references/task-body.md            # the one task-issue shape both routes write
    manual-qa/                         # compose the pass from the branch, drive it, capture findings
    triage/                            # QA findings back into children
  agents/prd-worker.md
```

No component sits at the plugin root; the `_shared` link there is packaging,
not a skill. A directory holding both a root `SKILL.md` and a `skills/`
subdirectory registers **twice** — once as a skill in its own right, once as a
plugin skill — and pays always-on token cost for both.

## Decisions

### `plugin.json` carries a `version`, and changing this plugin bumps it

This section used to argue the opposite — omit `version`, because it becomes
the install cache key and a forgotten bump strands consumers on stale files.
That risk is real and has not gone away; #57 reversed the decision anyway,
because abstaining from versions bought safety by giving up `--strict` (a
missing `version` is a warning, and `--strict` is warnings-as-errors) and by
having no enforcement at all.

The rule now:

- Bump `version` in `.claude-plugin/plugin.json` for any change to this
  plugin's contents — including `skills/_shared`, whose target install
  dereferences into every consumer's cache copy.
- Mirror the same value into `.claude-plugin/marketplace.json`. The two must
  agree; the catalog is what an install actually pins to.
- `python3 .github/scripts/validate_skills.py --base origin/main` enforces
  both, and is what makes versions safe to have. Without `--base` the bump
  check reports itself skipped and the rest still run.

ADR [0001](../../docs/adr/0001-version-the-plugins-and-enforce-the-bump.md) has
the argument; the `version` bullet in the project adapter's `## Repo
discipline` has the observed failure mode in full.

### The shared reference lives at `skills/_shared`

`skills/_shared` is a symlink to the repo's single canonical `_shared/`
(`../../../_shared`). Every skill's existing `../_shared/…` reference keeps
resolving with zero rewrites wherever the plugin is loaded from: live through
the link under `--plugin-dir`, and inside the tree in an install cache (which
carries the dereferenced copy the link pointed at).

The alternative was `plugins/prd-workflow/_shared` plus rewriting every
reference to `../../_shared/`. It was not needed: `claude plugin details`
reports **Skills (7), Agents (1)** with the symlink in place — the seven real
skills and no phantom entry for `_shared`, because a directory under `skills/`
with no `SKILL.md` does *not* register as a component. Measured, not assumed —
and re-measured on each skill added, which is why the count is a number and not
"all of them".

Keeping the same link at the same depth in every plugin is also what let
`triage` move here from `lk` without editing one of its `../_shared/…`
references.

`agents/prd-worker.md` sits one level higher than a skill does, so its own
`../_shared/…` references resolve at the plugin root rather than under
`skills/`. That is what the second link, `plugins/prd-workflow/_shared ->
../../_shared`, is for: same canonical target, same no-rewrite rule.

`_shared/fidelity-ledger.md` is the shared fidelity contract both links reach.
`to-task`, `work-on-task`, `to-prd` and `to-prd-tasks` cite its
numbered sections rather than restating them, and `prd-worker.md` follows §6.
`figma-tools`' `prototype-to-brief` writes the ledger those sections consume.

### Compat shims — gone (#26)

During the migration the five top-level directory names in this repo survived
as symlinks into `skills/`, plus a nested `skills/work-on-prd/agents/prd-worker.md`
pointing back at `../../../agents/prd-worker.md`, so the ~22 consumer symlinks
across four repos kept resolving while the cutover ran. #24 repointed every
consumer onto the plugin and #26 deleted all of them. Nothing links into this
plugin by a pre-plugin path any more, and `work-on-prd/SKILL.md` addresses the
agent at its real location, `../../agents/prd-worker.md`.

### The agent registers namespaced

A plugin namespaces every component it provides, so the type is
**`prd-workflow:prd-worker`** — not the bare `prd-worker`, which is what a
hand-placed `.claude/agents/prd-worker.md` registers. Observed in a fresh
session, not assumed. This matters more than it looks: `work-on-prd`'s
detachable path treats a non-resolving agent as expected and falls back to
`general-purpose`, so a wrong type name produces a run that looks completely
normal and is not.
