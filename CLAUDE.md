# CLAUDE.md

Canonical source repo for Liam's personal Claude Code skills, and the marketplace
that publishes them. **Every skill lives inside a plugin**, at
`plugins/<plugin>/skills/<skill>/`, with that plugin's agents in
`plugins/<plugin>/agents/`. Five plugins today — `prd-workflow`, `figma-tools`,
`ado-workflow` (the PRD workflow's ADO counterpart), `lk` (the personal skills), and `qa`
(the automated QA pass, for both trackers) — all catalogued in
`.claude-plugin/marketplace.json` as marketplace `liamklyneker`.

**There are no plain skills at the top level any more.** There used to be a second
route — one top-level directory per unpackaged skill — and it is gone, not deprecated:
adding a skill here means adding it to a plugin. The rest of the top level:

- `.claude-plugin/` — `marketplace.json`, the published catalog.
- `plugins/` — the packaged plugins.
- `docs/` — `adr/`, and nothing else. Documentation for humans; no session loads it.
- `_shared/` — **global reference only.** Docs several skills read, true in every
  project: `model-effort-heuristics.md`, `eligibility-policy.md`, `prd-eligibility.md`,
  `ado-eligibility.md`, `ado-workitem-authoring.md`,
  `spec-splitting-seams.md`, `ticket-source.md`, `ui-manifests.md`, `ui-standard.md`. No
  templates, no project values, ever.
- `install/` — what a project gets wired with: `bundles.md` (the manifest the installer
  reads), `adapter.template.md`, `gates/`, and the installer itself — `setup.md`,
  `interview.md`, `doctor.sh`. See `install/README.md` for the layout a wired project ends
  up with. Canonical copy, reached from inside every plugin by a packaging symlink — see
  below.

Two shapes were deleted rather than deprecated, and the validator now fails on both: the
migration's compat shims (top-level names that were **symlinks into `plugins/`**, #26,
along with the nested `work-on-prd/agents/prd-worker.md` link), and the self-host links
under `.claude/skills/` that used to make this repo load its own plugins live (ADR 0010).
Either one makes a skill reachable by a route the marketplace does not control. Don't
reintroduce them; author with `--plugin-dir` instead.

**What consumes this repo is not this repo's business.** It publishes a versioned
marketplace; whether a given machine has installed it, and at what version, is that
machine's concern. Don't read `~/.claude*` to answer a question about this repo and don't
audit consumers pre-emptively — a stale or broken install is an ordinary bug, fixed where
and when it surfaces. What *is* this repo's business is that the catalog is coherent and
every content change moves its plugin's `version`, because a missed bump strands a
consumer silently. ADR [0007](docs/adr/0007-a-marketplace-not-an-estate-manager.md) has
the argument, including why that one rule gets stricter rather than looser.

**A plugin namespaces everything it provides.** Skills invoke as
`prd-workflow:work-on-prd` and agents resolve as `subagent_type: prd-workflow:prd-worker`
— always, on every route, including `--plugin-dir`. There are no bare names left; the
plain-skill route that produced them is gone. Getting an agent type wrong does **not**
error — it degrades silently to `general-purpose` — so a successful run is never evidence
that the type resolved. Read the type name in a fresh session.

**Every plugin with a bundle ships a `setup` skill, and there is one installer behind all of
them.** `/prd-workflow:setup`, `/ado-workflow:setup`, `/figma-tools:setup`, `/lk:setup` and
`/qa:setup` each name the bundles their plugin ships and follow `install/setup.md`. The
plugin a stranger installs therefore already carries what writes its adapter. The installer
logic lives in `install/` once and is never forked into a plugin; a `setup` skill holds only
its plugin's bundle table. Several plugins write one adapter safely because setup gap-fills an
existing adapter and never deletes from it. The installer ships an executable
(`install/doctor.sh`) — the mechanical checks have to be deterministic, and a check that gets
paraphrased differently on each run isn't one. ADR
[0021](docs/adr/0021-every-plugin-ships-its-own-setup.md) has the argument.

**Two adapter rows are written by a skill, never by `setup`.** `## Design system` → `UI component
lab:` exists only in a library repo that has a lab: `/figma-tools:create-ui-component-lab` writes
it when it installs one, and `/figma-tools:design-component` reads it and follows its `guide:`
to turn a design brief into a proposed component the user steers in the lab; absent means there is
no lab. `## QA` → `Sibling apps` lists the other front-end apps of a product: `qa:prove-branch`'s
recipe learner writes an app into it the first time a recipe needs that app, after the developer
confirms it, and `qa:prove-branch` adds a role to an app the first time a run signs in to it;
`qa:setup-env` applies those same sections of `prove-branch` and writes the row by them alone; absent
means no sibling app is known. `setup` never asks for either row and never treats its absence as a gap.

**A skill ships a script for that reason and no other: the job is mechanical and must produce
the same answer twice.** Three do, today. The second is
`plugins/figma-tools/skills/ds-catalog/scripts/generate_catalog.py`, which enumerates a design
system's declarations into the generated half of a catalog — an enumeration that differed
between two runs would make "absent from the catalog means it does not exist" untrue. The third
is `plugins/lk/skills/sprint-plan/scripts/night.sh`, which runs the implementation loop once per
`runnable` row of a sprint plan under caps set outside the agent, and sets each row from the
run's exit code — a schedule read differently from one night to the next is one nobody can
predict the morning before. Prose is
still the default and the rest of the repo is prose; a script is the exception that has to earn
itself, and a script whose output is a judgement never does.

**The default answer to "does this fix need an eval case" is no.** A case is admitted only when
all four hold: the failure came back after a fix, the maintainer would not see it when it happens
again, a deterministic grader decides it in one run, and no free check (a validator rule, a script,
a template, a redesign) can prevent it. A failure the maintainer could never notice, such as private
data in a public issue or a broken contract in an unattended run, waives the first condition. An
issue that carries a `Recurrence of #N` line obliges an answer of "redesign or eval" before the work
closes, recorded in the pull request description. ADR
[0027](docs/adr/0027-eval-cases-are-earned-by-a-failure.md) has the argument.

**One skill installs an app it does not carry.** `figma-tools:create-ui-component-lab` puts a
UI component lab — a Vite + React app — into a library repo, and the app's code lives in its own
repository, `https://github.com/LiamKlyneker/ui-component-lab`, never in this one. The skill pins
a tag and the commit SHA that tag must resolve to, stops if they disagree, copies files out of a
shallow clone and runs nothing from it. The pin moves only with a plugin version bump. ADR
[0025](docs/adr/0025-a-skill-may-install-an-app-it-does-not-carry.md) has the argument and the
limits that keep it from becoming a general licence to fetch code.

`INSTALL.md` is the guide for getting any of it onto a machine — marketplace, config
directories, scopes, the dev mode, and the traps. Keep it accurate; it is written
from observed platform behaviour, and the platform has repeatedly differed from its
own docs.

## QA lands differently per tracker, and so do title prefixes

Both orchestrators still **commit nothing** for QA, and the adapter names no QA path on either
tracker — and **neither loop composes the pass any more.** `work-on-prd` labels the PRD
**`needs-qa`** and prints `/prd-workflow:manual-qa #<prd>`; `work-on-spec` puts a `needs-qa`
**tag** on the `[SPEC]` and prints `/ado-workflow:manual-qa`. Each applies its label iff a child
reported something a human can exercise, and **neither ever invokes the driver** — on demand is
the only trigger. **No `[QA]` issue on GitHub and no `[QA]` work item on ADO**; that type is
retired on both. Everything the loops used to post is gone with the comment that carried it: no
template, no `## Steps` headings, no step anchors, no `<!-- 75 80 -->` id trailers, no
never-edit rule, no failure suffix.
`manual-qa` **composes the pass itself, in its own session, from what actually landed** — it
finds the run's PR (GitHub by the PR body's `PRD: #<n>` resume key, ADO by the `[SPEC]`'s
ArtifactLink), reads the branch diff, the commits and the landed children, and lays the pass out
as **flows**: a name, an explicit `start from:` line, numbered sub-steps, and attribution from
the `(#N)` suffixes on the commits. The diff is the authority; a child's planned `## QA notes` is
context the diff overrules. Driving takes **one verdict per flow** from a human. A failure posts
`### [FINDING]` to a disposable, per-run `[FINDINGS]` issue on GitHub — find-or-created lazily on
the first failure, located by the same `PRD: #<n>` resume key the PR finder uses, and never
linked as a sub-issue of the PRD — or appends to **one `[FINDINGS]` work item per run** on ADO.
The PR itself gets nothing from QA: no comment, no label.
`triage` then promotes the survivors — into children on GitHub, and on ADO into a **`[TASK]` the
next run picks up**, closing the findings item. **On GitHub only a merge-blocker is linked to the
PRD as a sub-issue**, because that link is the sole input to discovery and therefore the schedule
bit itself: a deferred follow-up is filed **standalone**, naming the PRD in prose, and nothing
picks it up. No label gates a pick on either tracker — eligibility is *open ∧ every blocker done*
and reads none of them — so `deferred` and `ready-to-start` are scanning and bookkeeping
conventions, never filters. Never add a label check to the pick path, and never file a deferred
follow-up as a sub-issue to keep it visible; it will be worked. **ADO's `triage` has two outputs and only two**: a
`[TASK]` for what is being fixed now, and **one human-readable comment on the parent** for
everything else — deferred, already planned, rejected, owned by another team. It files no `[BUG]`,
files nothing into a related repo, and that comment carries **no tracker plumbing at all** — no
`[FINDINGS]`/`[SPEC]` ids, no finding or flow numbers, no work-item ids — because its reader is a
product owner who will not open any of them. ADR
[0013](docs/adr/0013-ado-triage-files-work-or-writes-to-a-human.md) has the argument, including
why GitHub has somewhere off the board to park a decision and ADO does not — amended 2026-08-24,
since it originally credited GitHub's `deferred` label with that parking and the label parks
nothing. On both trackers "already handled" is
simply "that item is closed" — one field read in the same fetch that loads the findings, since
each run gets a fresh findings issue rather than a queue. **The receipt is
output, never input**: a free-form comment on the PRD / `[SPEC]` saying which flows ran and how
they went, which nothing parses and no skill reads back, plus the `needs-qa` removal a human
still authorises. **Exactly three QA literals survive anywhere**: `### [FINDING]`, the
`[FINDINGS]` title prefix (registered in both adapters — triage's input on ADO, a human scanning
convention on GitHub, since the findings issue there is located by the PR finder's existing
`PRD: #<n>` resume key, not by its title), and `PRD: #<n>` in the PR body's machine block — and
that last one was already the PR body's, not a new one. `### [FINDING]` **is a parse
contract, not a title prefix** — hardcoded in both skills and deliberately absent from the
adapter, because a project free to edit it would get a triage pass that silently finds nothing.
Both QA pairs are **siblings that arrived at the same shape, not a shared file with two call
sites** — and now more literally so: both file findings to a disposable, per-run
`[FINDINGS]` issue rather than commenting on the run's PR/`[SPEC]`, both find-or-create it
lazily on the first failure, and both close it in `triage`. Every literal is still its own
tracker's, GitHub's HTML-comment id trailers never survived on
ADO at all (they are stripped out of a comment's API read, so ids ride in the open, backticked),
and the ADO findings item has its own shape in
`plugins/ado-workflow/skills/references/findings-item.md`. There was a shared QA-item reference
under `_shared/`; it was dissolved into two per-tracker halves, and both are gone now with the
`[QA]` artifacts they described. The reasoning for moving QA out of the repo at all is ADR
[0005](docs/adr/0005-qa-is-an-issue-not-a-committed-document.md) — whose two 440-line
evidence documents under `docs/qa/` were retired by ADR
[0010](docs/adr/0010-one-distribution-one-dev-mode.md), two supersessions after the loop
stopped producing them. The reasoning for the pass being **composed from the branch rather than
planned into a contract** — why a pass written before the code existed tested the plan, what the
three surviving literals are, and why the loop must not invoke the driver — is ADR
[0012](docs/adr/0012-the-qa-pass-is-composed-from-the-branch.md), which supersedes ADR
[0009](docs/adr/0009-the-qa-comment-is-a-parse-contract.md) and ADR
[0011](docs/adr/0011-azure-devops-qa-is-a-tickable-comment.md) **on the QA-artifact half of each
only**. Both surviving halves are load-bearing here: 0009's, that a PRD's children are still
native sub-issues; and 0011's plugin-membership rule, which is why `manual-qa` and `triage` sit
in `prd-workflow` and `ado-workflow` — beside the loop whose literals they share — and never in
`lk`. `qa:prove-branch` is the automated pass, in its own plugin for both trackers, and both
`manual-qa` copies stay until it has completed a run on a real project — ADR
[0020](docs/adr/0020-the-automated-qa-pass-gets-its-own-plugin.md) amends 0011's membership rule.

GitHub titles carry `[PRD]` · `[TASK]` · `[BUG]` · `[FINDINGS]` · `[IDEA]`, registered in the
adapter's `## Repo` → *Title prefixes* row, never hardcoded in a skill. **On GitHub they are a human
scanning convention, and no loop filters on them. Azure DevOps is the opposite, so
read the next paragraph before carrying this rule across.** A PRD's children are its **native GitHub
sub-issues**, read back from the sub-issues API (`_shared/prd-eligibility.md`), so an unprefixed
issue linked to a PRD is a full child while a perfectly prefixed one that was never linked is
invisible — a `[FINDINGS]` issue is deliberately never linked, so it never shows up as one. The
one place a prefix is still mechanical is `work-on-prd` stripping a leading
`[…]` group before slugging the branch. **One skill filters on them: `lk:tackle`** leaves `[PRD]`, `[TASK]` and
`[FINDINGS]` titles out of the issues it recommends, because a PRD with no children yet has nothing
but its title to identify it. The filter is safe there because it only narrows a suggestion: a wrong
prefix hides an issue from the list, and `/lk:tackle <issue>` still reaches it. Don't add a title
filter to a loop's discovery or pick path, and don't write a body
`## Parent` section to stand alongside the link — two sources of truth that can disagree is
exactly what the links removed. `lk:report` writes from outside: it runs in a consumer project, takes the session's conclusion
about a skill, and files it here as a sanitized `[BUG]` or `[IDEA]` carrying `needs-grill`. Its
sanitizing rule is an allow-list — the body may quote this repo and nothing else — plus a
mechanical scan, because this repo is public and an issue is permanent. `[IDEA]` is registered in
**this repo's** adapter and in no other — a consumer never files one on its own tracker, so
`install/adapter.template.md` does not carry it.

**On Azure DevOps the prefix is load-bearing, and that divergence is deliberate.** ADO titles
carry `[SPEC]` · `[TASK]` · `[FINDINGS]` · `[BUG]` — registered in the same adapter row, never
hardcoded — and **skills do filter on them**: `_shared/ado-eligibility.md` §3 keeps a sibling
only when its title starts with `[TASK]`. The reason is the board, not taste. **Everything the
loop creates is the same work-item type — a Task under one parent User Story** — because Task →
Task parenting is API-legal and product-hostile (it removes the parent from the taskboard and
disables reordering board-wide) and Bug-type items are requirement-level there, rendering as a
sibling swimlane rather than a child. So the prefix is the *only* thing separating a `[BUG]`
from a `[TASK]`. **`[BUG]` is now a purely human prefix** — hand-filed work, still registered in the
adapter, still dropped by every eligibility filter. No skill writes one. `triage` files a QA fix as
a `[TASK]`, which means **filing it schedules it**: there is no promotion step on this side, and the
user's approval during the pass is the only gate. Never assume the GitHub rule holds on both sides —
a mistyped prefix there returns an empty set, not an error, and a `[TASK]` prefix on something
nobody agreed to work puts it in the next run.

## Git workflow

**Branch and open a PR.** The standard workflow applies here with no exceptions —
if you are on `main`, branch first. This repo publishes a public marketplace, so a
change to a `SKILL.md` is a change to what an agent does on someone else's machine;
it earns a diff to read and a green CI run before it lands, the same as code.

This repo previously ran direct-to-main. It no longer does. If you find a doc still
saying otherwise, that doc is stale — fix it.

Unchanged: **still only commit or push when Liam asks.** This governs *how* changes
land, not *whether* to make them unprompted.

## GitHub, and what `gh` may and may not do here

`gh` is authenticated as `LiamKlyneker` with scopes `gist`, `read:org`, `repo`,
`workflow`. That covers issues, PRs, releases, repo settings and workflow files. It
does **not** cover org/user Projects (`project`), packages, or org admin — if a task
needs those, say so rather than improvising around it.

This is a **public** repo, and its content is executable instruction, so a few things
are settings, not conventions:

- **`main` blocks force-push and deletion**, via the `main-history-protection`
  ruleset, with **no bypass actors** — the block applies to Liam and to admin tokens
  too. Never reach for `git push --force` on `main`; if history genuinely has to be
  rewritten, that is a conscious ruleset change and Liam's call, not something to
  work around.
- **CI must stay fork-safe.** `.github/workflows/validate.yml` triggers on
  `pull_request`, never `pull_request_target` — the latter would run fork code with a
  writable token and secrets. Keep `permissions:` least-privilege and keep every
  action **pinned to a commit SHA**; the repo now enforces SHA pinning, so a tag
  reference will be rejected outright.
- **Structural changes must pass `python3 .github/scripts/validate_skills.py`** — it
  checks the marketplace catalog, plugin manifests, skill and agent frontmatter,
  symlink integrity, and `_shared` references. Run it before committing anything that
  moves a skill, renames one, edits a manifest, or touches a symlink. Standard library
  only; don't give this repo a dependency manifest.
- **Secret scanning and push protection are on.** A blocked push is a real finding —
  read what it caught, don't retry past it.
- Contributors have no push access; fork-and-PR is the only outside route.
  `CONTRIBUTING.md` and `SECURITY.md` state the review posture — a skill PR gets read
  as code, because prose here is what an agent executes on someone else's machine.
  Keep those two files true if the workflow changes.

## One distribution, one dev mode

**A skill reaches a machine exactly one way: as a versioned plugin installed from the
marketplace.** There is no second route, no supported fallback, and no alternative worth
describing. Full instructions: `INSTALL.md`. The argument, and why the old second route was
right until it wasn't, is ADR
[0010](docs/adr/0010-one-distribution-one-dev-mode.md).

**Authoring is `--plugin-dir`.** An installed plugin is a *copy* keyed by `version`, so
edits in this working tree are invisible to it — and so are committed and pushed ones,
because a reinstall at an unchanged version is a silent no-op. So don't author against an
install. Load the working tree directly:

```bash
# from this repo's root — repeatable, session-scoped, works on any branch
claude --plugin-dir plugins/lk --plugin-dir plugins/prd-workflow
```

Nothing is copied, nothing is recorded, and the loaded copy takes precedence over an
installed one for that session. Before opening a PR, `claude plugin validate <path>` checks
a plugin or the marketplace manifest without installing anything; `claude plugin tag`
creates the release tag and fails if `plugin.json` and the catalog entry disagree.

**Two different things are called "symlink" here, and only one of them is abolished.**

- **Delivery symlinks** — a link into a `.claude/skills/` directory that makes a plugin
  load. **Gone, and the validator fails on them.** That includes this repo's own former
  self-host links.
- **Packaging symlinks** — `plugins/*/skills/_shared -> ../../../_shared` and
  `plugins/*/skills/install -> ../../../install`. **These are build mechanics and they stay.** Install dereferences them into each
  cache copy, which is the whole reason a relative reference resolves identically from a
  working tree and from a cache directory.

The rule is not "no symlinks". It is *no symlink decides whether a skill loads*.

Rules that follow from this:

- A relative `../_shared/…` inside a skill resolves to this repo's global reference.
  That is unambiguous **because no project owns a `_shared/`** — project facts live in
  `<repo-root>/.claude/project/` instead. Inside a plugin the reference is
  `skills/_shared`, a symlink to the same canonical directory, dereferenced into the
  install cache; that copy is a regenerated build artifact, not a fork. Don't
  reintroduce a project-side `_shared/`, and don't add "you may have resolved the
  wrong file" warnings back to the skills; the layout is what makes them unnecessary.
- **A directory a packaged skill reaches by relative path gets a packaging symlink under
  `skills/`, never a rewritten path.** Every `setup` skill reads the installer as
  `../install/setup.md`, so `plugins/*/skills/install -> ../../../install` is what keeps
  every one of those references byte-identical — live
  through the link under `--plugin-dir`, and dereferenced into the cache on install.
  Rewriting the paths instead would have worked in the working tree and broken every
  installed copy, since a cache copy has no repo root above it to reach back into.
- Skills address exactly three things: global reference as `../_shared/x.md`, the
  project as `<repo-root>/.claude/project/adapter.md`, and project-specific gates
  **never by name** — the adapter's `## Project gates` registry names them and
  skills follow the pointer. That last rule is what keeps a skill generic instead
  of forked to hardcode one project's filename.
- **Packaging never moved the project.** The adapter path resolves against whichever
  project the session is running in, at runtime, so it works unchanged from a plugin
  cache directory. Only *creating* the adapter is a bootstrapping problem, which is
  why `setup` keeps that half and places nothing.
- Adding a skill means adding the directory under `plugins/<plugin>/skills/` — nothing
  else; the plugin's inventory is discovered, not listed. There is no other kind of skill
  to add. It is reachable under `--plugin-dir` immediately, and reaches a consumer when
  the plugin's `version` moves and they update.
