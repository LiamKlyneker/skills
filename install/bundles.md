# Bundles

What each plugin's `setup` skill bootstraps. A **bundle** is a named set of skills that are only
useful together, described here by the one thing no distribution mechanism can deliver:
**which `##` sections of the project's adapter they need filled**, plus any gate template
the set implies.

That mapping is the whole point. It is what makes the install interview finite and
bundle-specific instead of asking every question every time, and it has no home anywhere
else. The installer **reads this file** rather than hardcoding a section list.

**Bundles do not list skills.** Getting the skills themselves onto a machine is the
platform's job — `/plugin marketplace add LiamKlyneker/skills` and `/plugin install`. The
catalog owns the inventory; this file owns the questions.

## Bundle is not plugin

Two separate namespaces, and they are only *sometimes* the same set. Never let a reader
assume otherwise:

| Bundle | Distributed as | Same set? |
|---|---|---|
| `prd-workflow` | the `prd-workflow` plugin | **No** — the bundle is the five loop skills, and the plugin also ships `manual-qa` and `triage`, which the `prd-qa` bundle asks for instead. It read **Yes, today** right up until `triage` moved in from `lk`; nothing about the bundle changed, the plugin simply grew past it |
| `ado-workflow` | the `ado-workflow` plugin | **No** — the bundle is the four `[SPEC]`-loop skills and the `spec-worker` agent, and the plugin also ships `manual-qa` and `triage`, which the `ado-qa` bundle asks for instead. It read **Yes, today** right up until those two were born in it; nothing about the bundle changed, the plugin simply grew past it — the same way `prd-workflow` did |
| `prd-qa` | two skills of the `prd-workflow` plugin | **No** — the bundle is `manual-qa` + `triage`, two of the seven skills `prd-workflow` ships. Installing the plugin is not adopting the bundle, and the bundle does not want the plugin's other five. `prd-workflow` therefore maps to **two** bundles, which is exactly why the plugin's name being shared with one of them proves nothing |
| `ado-qa` | two skills of the `ado-workflow` plugin | **No** — the bundle is `manual-qa` + `triage`, two of the six skills `ado-workflow` ships, and it asks a section the loop bundle does not. Same shape as `prd-qa`, one tracker over |
| `grill` | two skills of the `lk` plugin | **No** — the bundle is `grill` + `deep-grill`, the interviews. `lk` maps to two bundles, and most of its skills ask for nothing |
| `tackle` | one skill of the `lk` plugin | **No** — the bundle is `tackle` alone, and it asks for sections `grill` does not |
| `figma-tools` | the `figma-tools` plugin | Yes, today |

`figma-tools` was called `figma` here until the plugin took that name and then had to give
it up: `figma@claude-plugins-official` already owns it, and the clash stops the plugin
loading outright. The bundle followed the plugin rather than keeping a name that now points
at somebody else's integration. A bundle and a plugin sharing a name still does not make
them the same set; where the table says "yes" it is reporting today's lists, not a rule.

`grill`, `prd-qa` and `ado-qa` are the standing proof that the two namespaces come apart,
and they now prove it from both directions and on both trackers. `grill` is a **pair of
skills inside `lk`** — a bundle smaller than the plugin that carries it. `prd-qa` and
`ado-qa` are **two skills inside a plugin that is also named after a different bundle**, so
`prd-workflow` and `ado-workflow` each answer to two bundles at once while being neither of
them. The only row left saying "yes" is `figma-tools`, and it says *today*. A bundle is a
set of adapter questions; a plugin is a unit of distribution. Nothing requires them to line
up, and here they demonstrably do not.

`figma-tools` used to prove something else as well — that a bundle could ask *nothing*, since
its skills read global reference only. **It no longer does.** Its brief skills resolve against a
per-project existence source and name a project gap backlog, and both of those are project facts, so the
bundle now needs `## Repo` and `## Design system` filled like any other. Every bundle in this
file asks for at least one section today; the empty-list case below is schema that nothing
currently uses, not a live example.

## Schema

One `##` section per bundle, named by its slug. Every field is a bold-labelled list
item, exactly these keys, in this order:

| Field | Meaning |
|---|---|
| **Status** | `ready` — bootstrappable. `pending #N` — refuse and point at the issue. |
| **Adapter sections** | `##` headings of `<repo-root>/.claude/project/adapter.md` this bundle needs filled. Empty means the bundle is adapter-free — no adapter, no interview, no questions. **No bundle here is empty today**; the case stays defined because a future one may be. |
| **Gates** | Gate templates to offer, and where they land. Optional by definition — a gate exists only where a project has a silent-failure class. |

Section headings are matched by **prefix**, so `## Sources of truth` matches the
template's `## Sources of truth (recon + hard gates)`. A project whose adapter spells the
parenthetical differently still matches, which is the point — the heading's tail is prose
and free to change.

## Which tracker a bundle implies

The adapter template is **tracker-parametric**: `## Repo` and `## One-time repo
preconditions` each carry a `### GitHub` and an `### Azure DevOps` sub-section, and a
filled adapter keeps exactly one of the two. Which one is not a question worth asking
twice, because the bundle already answers it:

| Bundle | Implies `Tracker:` |
|---|---|
| `prd-workflow`, `prd-qa`, `tackle` | `github` |
| `ado-workflow`, `ado-qa` | `azure-devops` |
| `figma-tools` | **either — ask.** The one bundle that files on both trackers, so it reads the `Tracker:` line rather than implying one |
| `qa` | **either — ask.** `prove-branch` runs on either tracker and reads the `Tracker:` line rather than implying one; the installer settles that line exactly as it does for `figma-tools` |
| `grill` | neither — a grill is tracker-agnostic recon that runs *before* `to-prd` or `to-spec`, so there is nothing tracker-shaped to write |

The installer reads this table rather than hardcoding the mapping, exactly as it reads
**Adapter sections** rather than hardcoding a section list. A project runs one tracker, so
a bundle whose implied tracker contradicts an **existing** adapter's `Tracker:` line is a
conflict to surface and stop on — never something to resolve by rewriting the line or
deleting a section. See [`setup.md`](setup.md), step 3a, for the one
narrow case in which a tracker sub-section is deleted at all.

**"Neither" is not a licence to pick one, and "either" is not the same as "neither".** They are
two different rows and they behave differently at install time:

- **`grill` — neither.** The one bundle that needs a section but no tracker: it writes no
  `Tracker:` line and deletes neither `###` sub-section, leaving the choice to whichever
  tracker-bound bundle is installed next. That later install finds an adapter with no
  `Tracker:` line and **both** sub-sections still present, which is the gap-fill case in step
  3a and not a contradiction to stop on.
- **`figma-tools` — either, so it asks.** Its *DS-gap backlog* row lives *inside* the tracker
  sub-sections of `## Repo`, and the brief skills read the ticket from the `Tracker:` line when
  there is no `Ticket source:` line. So this bundle settles a tracker exactly like a tracker-bound
  one — it just gets the answer from the human instead of from this table. On a fresh copy: ask, write the
  `Tracker:` line, delete the other sub-section. Against an adapter that already names a
  tracker: **never a conflict** — either tracker can carry its row, so gap-fill and ask
  nothing. Against `grill`'s leftover (no `Tracker:` line, both sub-sections): ask, and that
  answer settles it for good.

---

## `prd-workflow`

The PRD → issues → implementation loop, and the single-task route beside it (`to-task` →
`work-on-task`). The reason the adapter exists.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Commands`, `## App facts`, `## Verify ladder`, `## Project gates`, `## Repo discipline`, `## One-time repo preconditions`
- **Gates:** none by default — `install/gates/gate.template.md` on request only

Which skill drives which section, so a partial adoption can drop questions:

| Section | Wanted by |
|---|---|
| `## Repo` | all five workflow skills — including the **title prefixes**, which every one of them either writes or filters on |
| `## Commands`, `## Verify ladder` | `to-prd-tasks`, `to-task`, `work-on-prd`, `work-on-task` |
| `## App facts` | `work-on-prd` (pasted into every worker prompt) |
| `## Project gates` | `to-prd`, `to-prd-tasks` |
| `## Repo discipline` | `work-on-prd`, `work-on-task` |
| `## One-time repo preconditions` | `work-on-prd` (the `Closes #N` setting) |

Every row names a skill this plugin ships. `## Sources of truth` used to be here too, for
`deep-grill` alone — it moved to the `grill` bundle, which is where a project that runs the
interviews answers for it.

## `ado-workflow`

The same loop against an Azure DevOps board: `[SPEC]` → `[TASK]`s → implementation, run by
`work-on-spec`. `prd-workflow`'s sibling, and it needs almost the same facts.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Commands`, `## App facts`, `## Verify ladder`, `## Project gates`, `## Repo discipline`, `## One-time repo preconditions`
- **Gates:** none by default — `install/gates/gate.template.md` on request only

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Repo` | all four workflow skills — and it carries far more here than on GitHub, though the gap has narrowed: both trackers now register **title prefixes** there. The `### Azure DevOps` sub-section holds the org, the **two** projects (work items and repo, routinely different), the team, the repository, the work-item type, the three board states, the title prefixes and the branch pattern. None of it is discoverable from the tree, which is why every one of them is a question |
| `## Commands`, `## Verify ladder` | `to-spec-tasks` (every `[TASK]` names its own verify command), `work-on-spec`, and `spec-worker` through the adapter `work-on-spec` pastes into each worker prompt |
| `## App facts` | `work-on-spec` (pasted into every worker prompt) |
| `## Project gates` | `to-spec`, `to-spec-tasks` |
| `## Repo discipline` | `work-on-spec`, and `spec-worker` for the scoped `CONTEXT.md` rule |
| `## One-time repo preconditions` | all four — its `### Azure DevOps` sub-section names the MCP server key and the exact spelling of the board states, and both fail *silently* when wrong: a server under the wrong key reads as unconfigured, and a near-miss state name is a no-op rather than an error |

**This bundle's section list and `prd-workflow`'s are now the same set**, and neither asks
anything about QA. They used to differ by exactly one row, back when `work-on-spec` created
a per-run `[QA]` work item while `work-on-prd` committed a document to a path the adapter
named. **Neither loop does either any more**: both end a run by posting a tickable comment
on the parent artifact and marking it `needs-qa`, and the `[QA]` work item is retired. So
that row was removed from the template and from both lists rather than added to this one —
do not restore it to either. The shape of a QA artifact ships with the plugins —
`work-on-prd`'s `## Loop end` for GitHub, `work-on-spec`'s own `## Loop end` for ADO, plus
`plugins/ado-workflow/skills/references/findings-item.md` for the work item a failed ADO
pass writes into — and none of it is something an installer can ask a human for; the
argument is ADR 0006, carried to this tracker by ADR 0011.

**The `manual-qa` and `triage` skills this plugin also ships are not in this bundle.** They
are `ado-qa`, below, and they want a section no loop skill on the list above reads.

The row that looks like a GitHub leftover is real. `## One-time repo preconditions` survives
even though the ADO side has no analogue of GitHub's un-queryable auto-close setting (the pull request's completion options transition
the linked work items instead): what is left there is the MCP server and the board-state
spelling, both human-checked once.

## `prd-qa`

The QA loop that runs against a PRD branch before merge, in both halves: `manual-qa`
drives the run's QA comment step by step and captures what fails as findings on the PR,
and `triage` promotes the survivors into executable issues.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Verify ladder`, `## Sources of truth`, `## Repo discipline`
- **Gates:** none

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Repo` | both — `manual-qa` for which tracker holds the QA comment and which repo's PR takes the findings; `triage` for where it files, the `Related repos` it routes across the contract boundary, and the **title prefixes** it files bugs under |
| `## Verify ladder` | both — `manual-qa` reads the **L5** rung, which is what makes a step that cannot name a config dir, a command and an expected result a finding rather than a shrug; `triage` because every filed issue names its verify step |
| `## Sources of truth` | both — the project explorer agent, which `manual-qa` spawns for on-demand elaboration of a step and `triage` for root-causing, plus the contract-boundary one for `triage`'s cross-repo findings |
| `## Repo discipline` | `triage` — scoped `CONTEXT.md` loading |

The `[FINDING]` marker the two skills hand off on is deliberately **not** an adapter
question. It is a parse contract hardcoded in both, not a scanning convention: a project
that could edit it would get a `triage` that silently finds zero findings and reports
a clean PR.

**Pairs with `prd-workflow`, doesn't replace it.** `triage` files issues shaped like
`to-prd-tasks` children, so `work-on-prd` / `work-on-task` execute them with no new
machinery. Adopting `prd-qa` alone is legal but leaves nothing downstream to run the
issues it files — say so rather than silently bootstrapping both.

The other direction is tighter still: `manual-qa` drives the QA **comment** a
`work-on-prd` run posted, so adopting `prd-qa` without the loop that writes one leaves it
with nothing to drive — its ad-hoc capture path still works, but that is the smaller half.

Note the asymmetry that creates: the two bundles are separate adoptions, but they arrive
in **one plugin**. Installing `prd-workflow` puts `manual-qa` and `triage` on the
machine whether or not `prd-qa` was adopted — a skill being present is not the same as its
adapter questions having been answered, and it is the adapter that decides whether it can
run.

`triage` degrades rather than breaks where the adapter says "None": no related repo
means every finding is a this-repo finding, and no contract-boundary explorer agent
means a cross-boundary root cause gets filed locally and flagged as unmodelled.

## `ado-qa`

`prd-qa`'s sibling, one tracker over: the QA pass that runs against a `[SPEC]`'s branch
before merge. `manual-qa` drives the run's QA comment on the `[SPEC]` step by step and
appends what fails to that run's `[FINDINGS]` work item; `triage` reads that one item,
promotes the survivors into `[BUG]` work items under the same parent, and closes it.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Commands`, `## Verify ladder`, `## Sources of truth`
- **Gates:** none

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Repo` | both — its `### Azure DevOps` sub-section gives the org, the **work-item project**, the work-item type and the board states; `manual-qa` also reads the `Tracker:` line and **aborts** unless it says `azure-devops`, and `triage` also reads *Related repos* for the contract boundary. The **title prefixes** matter more here than anywhere else on this page: see below |
| `## Commands` | `triage` — every `[BUG]` it files names the exact verify commands a cold worker will run, and this is the row `prd-qa` does not have |
| `## Verify ladder` | both — `manual-qa` reads the **L5** rung, which is what makes a step that cannot name an entry point, a command and an expected result a finding rather than a shrug; `triage` because every filed `[BUG]` names its verify step |
| `## Sources of truth` | both — the project explorer agent, which `manual-qa` spawns for on-demand elaboration of a step and `triage` for root-causing, plus the contract-boundary one for `triage`'s cross-repo findings |

That list is **derived from the two skills' own `## Project facts` tables**, not copied from
`prd-qa`. It differs from `prd-qa`'s in both directions: it **gains `## Commands`**, because
an ADO `[BUG]` body spells the verify commands out where the GitHub one points at the ladder;
and it **drops `## Repo discipline`**, because ADO `triage` reaches a scoped `CONTEXT.md`
through the `scoped-context` skill rather than through an adapter section.

**Why this is its own bundle rather than rows on `ado-workflow`.** `## Sources of truth` is
not on that bundle's list — no `[SPEC]`-loop skill reads it — and both skills here do. Folding
them in would interview every ADO *loop* adopter about explorer agents nothing they installed
reads, and a bundle-specific interview is the entire reason this file exists. It is the same
asymmetry that produced `prd-qa` on the GitHub side and `grill` in `lk`, so this follows the
convention rather than inventing one.

The `[FINDING]` marker the two skills hand off on is deliberately **not** an adapter question,
for `prd-qa`'s reason exactly: a parse contract hardcoded in both, and a project free to edit
it would get a `triage` that reads the findings item, matches nothing, and reports a clean
pass.

**The title prefixes are load-bearing on this tracker**, and that makes the `## Repo` answer
higher-stakes than its GitHub counterpart. `[SPEC]`, `[TASK]`, `[FINDINGS]` and `[BUG]` are all
the same work-item type under one parent, so the prefix is the only thing telling them apart —
a wrong answer here returns an empty set rather than an error. Read it back to the human.

**Pairs with `ado-workflow`, doesn't replace it.** `triage` files the findings that are being
fixed as `[TASK]`s shaped like `to-spec-tasks`' own, so a later `work-on-spec` run executes one
with no new machinery and no promotion step; everything it is *not* fixing becomes one human
comment on the parent instead of a work item. And `manual-qa` composes its pass from what a
`work-on-spec` run landed on the branch, so adopting `ado-qa` without the loop that produces one
leaves it with nothing to drive.
The asymmetry `prd-qa` notes holds here too: the two bundles are separate adoptions but arrive
in **one plugin**, so installing `ado-workflow` puts both skills on the machine whether or not
`ado-qa` was adopted. A skill being present is not the same as its adapter questions having
been answered.

`triage` degrades rather than breaks where the adapter says "None": no related repo means
every finding is a this-repo finding, and no contract-boundary explorer agent means a
cross-boundary root cause gets filed locally and flagged as unmodelled.

## `qa`

The automated QA pass and the files it starts from, in three commands: `/qa:setup` once, to write
this bundle's sections; `/qa:setup-env` once, to sign in to staging and prove the first recipe; then
`/qa:prove-branch` on each branch. `build-knowledge` derives a page's `KNOWLEDGE.md` from its code;
`setup-env` opens the staging URL in a visible browser for the developer to sign in, asks what must
exist before a tester can use the app, and learns and makes that one item by `prove-branch`'s rules,
or saves the session alone when the project forbids staging writes; `prove-branch` resolves the run from the checked-out branch, composes
flows from the diff, the ticket's acceptance criteria and the touched pages' knowledge files,
resolves the data each flow starts from to an item an earlier run made or one a recipe in the
project's QA folder makes, and, when the project permits writes to staging, learns a missing recipe
from the code, the screens and the developer, and makes those items there after its approval gate
under write rules; it then drives the flows in a real browser against the pull request's
preview deployment, and posts one receipt to the ticket that lists every item it made.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Commands`, `## Verify ladder`, `## QA`, `## Sources of truth`
- **Gates:** none

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Repo` | `prove-branch` — the `Tracker:` line, which decides where the run's ticket and pull request are read from and where the receipt is posted, plus that tracker's sub-section for the repo and default branch |
| `## Commands` | `prove-branch` — the commands that build and boot what a flow exercises, when a flow needs more than the preview deployment |
| `## Verify ladder` | `prove-branch` — the **L5** rung, which says what exercising this app means and so what a flow's steps are written against |
| `## QA` | `prove-branch`, and `setup-env`, which reads the same rows by `prove-branch`'s rules except the session method, the preview URL pattern, the feature-flag override, *Time zone* and *Preview basic auth* — the optional *Sibling apps* row, the other front-end apps of the product by label, repo folder name and staging URL, which `prove-branch`'s recipe learner reads and **writes** when a recipe first needs an app and the developer confirms it, which `prove-branch` reads to sign in to an app a recipe is made in and adds a role to, and which the interview therefore never asks and never treats as a gap; the session method and the credential variable **names** per role, which `prove-branch` signs in with; the *Staging URL* row, the app's staging base URL, which `setup` asks, `doctor` checks is an `http(s)` URL, and `prove-branch` makes items on; the *QA folder* row, the folder that holds the project's recipes and made-items file, which defaults to `.claude/project/qa/`, which `setup` asks and writes no file into, and which `prove-branch` reads and writes; the browser automation consent, which `prove-branch` reads; the *Staging writes* row, `yes` or `no`, which `setup` asks once and `prove-branch` reads to decide whether it makes the items its flows start from; the preview URL pattern and the feature-flag override, which `prove-branch` reads; the optional *Time zone* row, the users' time zone, which `prove-branch` compares with the browser's; and the optional *Preview basic auth* row, the two variable **names** for HTTP Basic Auth in front of the preview, which `prove-branch` reads. Every value is non-secret: the interview never asks for a credential value or a state, and never writes a credential |
| `## Sources of truth` | `prove-branch` and `build-knowledge` — the project explorer agent, for reading the code behind a flow it composes from the diff, or a component a page imports from far away |

**Pairs with either loop, and with `prd-qa` or `ado-qa` for `triage`.** `prove-branch` runs
against a branch that `prd-workflow` or `ado-workflow` produced and reads the `Tracker:` line
to tell which, so the bundle implies either tracker and the installer settles the line as it
does for `figma-tools`. The tracker's own `triage` handles what a flow fails, and it arrives with
the `prd-qa` or `ado-qa` bundle; adopting `qa` alone is legal, and leaves a failed flow for a
human to file.

Bundle and plugin here share the name `qa`, as `prd-workflow` does, and the shared name proves
no more here than it does there: the bundle is a set of adapter questions and the plugin is a
unit of distribution.

## `grill`

The two interviews that run **before** either loop: `grill` inline on one thread, and
`deep-grill` with recon subagents and hard gates for anything that crosses a boundary.

- **Status:** ready
- **Adapter sections:** `## Sources of truth`
- **Gates:** none by default — `install/gates/gate.template.md` on request only

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Sources of truth` | `deep-grill` only — the project explorer agent, the contract-boundary one, and the access-policy source its Data & Access Manifest gate reads before the interview starts |

**One section, and one skill wants it.** `grill` reads **nothing** from the adapter — it is
the lightweight inline interview and explores on the thread it is invoked from — so the whole
of this bundle's interview is `deep-grill`'s three sources of truth. Ask against the table,
not against the `lk` plugin's inventory.

That asymmetry is why this bundle exists at all. `## Sources of truth` used to ride along on
`prd-workflow` and `ado-workflow`, which meant every adopter of a loop was interviewed for
three agent names belonging to a skill they may never have installed. The section now lives
where the skill that reads it does.

`deep-grill` also reads the adapter's `## Project gates` registry and runs every gate whose
trigger the plan matches — but that is not an interview question here. A project with no
extra gates needs no such section, and a project that accepts the gate template gains
`## Project gates` as the place its gate is registered — an adapter section arriving through
a gate rather than through the bundle's own list. (`figma-tools` used to be the other example
of that route; it asks for two sections outright now.)

Adopting this bundle alone is entirely normal: a grill is useful with no loop downstream, and
its output is a conversation, not a tracker artifact. That is also why it implies neither
tracker — see *Which tracker a bundle implies* above.

## `tackle`

`lk:tackle`: choose an open issue, then build it and open the pull request in the same session.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Commands`, `## Verify ladder`
- **Gates:** none — it runs the gates `## Project gates` already registers, and offers no template

Which section drives what:

| Section | Wanted for |
|---|---|
| `## Repo` | the repo and its default branch; the title prefixes, which `tackle` filters on to leave out work the PRD loop owns; the optional `Branch pattern:` and `PR template:` rows; and the optional **`Design surface:`** row, which no other skill reads |
| `## Commands`, `## Verify ladder` | the checks that must pass before the pull request, and the command that boots the app to show a design in it |

The skill also runs with no adapter, from `CLAUDE.md`, the package scripts and the CI files. The
bundle exists for the facts those files do not state, and `Design surface:` is the main one.

## `figma-tools`

Design → spec, and the UI-primitive skills that consume the same reference. Two design sources: a Figma canvas, and a designer-authored code prototype.

- **Status:** ready
- **Adapter sections:** `## Repo`, `## Design system`
- **Gates:** `install/gates/ui-manifests.template.md` → `.claude/project/ui-manifests.md`, optional

Which skill drives which section:

| Section | Wanted by |
|---|---|
| `## Repo` | `figma-to-brief` and `prototype-to-brief` — the **DS-gap backlog**, only to *name* a proposed gap in a brief; they file nothing. Also the optional **`Ticket source:`** line, through `_shared/ticket-source.md`: where the ticket they are handed is read from, when that is not the `Tracker:` line. Absent means the `Tracker:` line, and no other skill reads it. |
| `## Design system` | `figma-to-brief` and `prototype-to-brief` — the design-system source; the **catalog pointer**, which is the only place the catalog is ever named; the **fingerprint command** behind its soft staleness check; the **three class-prefix facts** (Tailwind class prefix, CSS variable prefix, consumer-facing emission form — separate facts, and collapsing them makes a brief recommend a class the app cannot write); and the **icon resolution ladder**, which is per-project and multi-source. Plus two optional rows that degrade silently: the usage-rules sources (absent → the brief cites nothing; **the row may name several**, because UI rules routinely sit in more than one skill), and the **fixed scorecard**, the one row here that `figma-tools` does not read — `prd-workflow`'s `to-task`, `work-on-task` and `to-prd-tasks` take a ticket's `## Scorecard` and `## Polish checklist` from the file it names, and derive them from the design brief's fidelity ledger when it is absent. Plus the optional `### Prototype source` sub-section, which `prototype-to-brief` alone reads — its rows say which repo the designers' prototypes live in and how a preview URL resolves to a ref and a path — or, instead of that pair, which directory in this tree holds one — plus which files form the spec there, what shape that spec is, and where a step's screenshot sits. **Absent means this project's designers ship no code prototypes**, and that skill stops when invoked; nothing else notices. Also the **repo role**; the optional **`Provisional marker`** row, which `design-component` reads; and, where that role is `library`, the two library conventions below. Last, the optional **`UI component lab:`** row, which `design-component` reads and `create-ui-component-lab` writes when it installs a lab in a `library` repo — never asked, so it is not a gap when absent |

**One question in `## Design system` gates the rest.** The **repo role** — `consumer` or
`library`, and an absent row means `consumer` — is asked first, because it decides whether the
rest of the section exists at all:

- **`consumer`** (the default, and every adapter written before the row existed): the two
  library-convention rows are **not asked and not written** — left out of a fresh copy the way
  any inapplicable template row is. A consumer repo renders the design system and files gaps
  against it; it has no variant mechanism of its own to declare.
- **`library`**: two more rows, all of them facts about the design system's own source that no
  file states outright — the **variant mechanism** (a ladder in the icon ladder's shape: the
  primary declaration, the fallback, the shapes that are the *implementation* rather than the
  declaration, plus the repo's own trap), the **token pipeline** (a generator plus the source it
  consumes → a spec may state a literal source edit; no generator → a coordinated file-edit
  list). `figma-to-brief` and `prototype-to-brief` read both, because they name the source a
  library repo's existence list is assembled from.

**`Provisional marker` is optional in a `library` repo.** `design-component` reads it, and an
adapter without it uses the skill's default, so a "no" is a complete answer and nothing warns.

The role is an **intent, not an inference**: a repo containing a `components/` directory is not
thereby a library, so it is asked and never read off the tree. `ds-catalog` asks the same
questions where the adapter has no answer yet, and writes the rows — an install is not the only
route into the section.

**Not adapter-free.** The brief skills resolve every value against a per-project existence source
and name a project gap backlog, and neither has anywhere else to live. So this bundle
runs a real interview like every other one.

Neither optional row is a question worth pressing on. "There is no best-practices doc" and
"a human implements it" are the normal answers, they are what absence already means, and a
run must never warn about either.

The optional `ui-manifests.md` gate is unchanged: a project that wants its own primitive
homes, real token files and stack-specific traps named registers one, the same way as any
other gate, in the `## Project gates` registry this adapter now has regardless.

`tokens-init` and `figma-component` were the two deprecated top-level skills this bundle
superseded. They were part of no bundle and no plugin, and ADR
[0010](../docs/adr/0010-one-distribution-one-dev-mode.md) deleted them; #14 tracks what
the UI Primitive and Token manifests still need.
