---
name: to-spec-tasks
description: Slice a `[SPEC]` work item into the `[TASK]` work units that implement it, on Azure DevOps. Always produces at least one `[TASK]`. Use in a fresh session against a `[SPEC]` URL or id, or against a local `[SPEC]` file with `--out <dir>` to write the `[TASK]` bodies to disk instead of the tracker.
---

# To Spec Tasks

```
/ado-workflow:to-spec-tasks <spec-id | spec-url | spec-file> [--out <dir>]
```

Take a `[SPEC]` work item and create the `[TASK]` work units that implement it.

| Argument      | Meaning                                                                                                                                                                                  |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `<spec-id>`   | the `[SPEC]` work item's id, or its URL. Fetched in step 1.                                                                                                                              |
| `<spec-file>` | a local `[SPEC]` file: a line `id: <n>`, a line `rev: <n>`, then the title line, one blank line, and the description body. The two header lines stand in for the work item's id and `rev`. |
| `--out <dir>` | optional. Given, each `[TASK]` is written to `<dir>/task-<k>.md` and nothing is created on the tracker — see step 6.                                                                     |

A `[SPEC]` **always produces at least one `[TASK]`**. The spec is a document, never a work
unit — the same relationship a PRD has to its child issues on the GitHub side. So this skill
never decides *whether* to break a spec down; it decides only **where the cuts fall**, and a
spec with no seam in it yields exactly one `[TASK]` covering the whole thing, never zero.

**Every skill in this plugin is namespaced**, on every route — installed from the
marketplace or loaded with `claude --plugin-dir`: `/ado-workflow:to-spec-tasks`,
`/ado-workflow:next-task-to-implement`, and so on. Only a bare symlink into a config's
`skills/` directory — the pre-plugin route — gives the unprefixed `/to-spec-tasks`.
Unprefixed names below are shorthand for whichever form your route provides.

Hard rules 5–9 of `../_shared/fidelity-ledger.md` §2 apply to every `[TASK]` body this skill
writes: never translate a ledger fact into a utility class, never name a DS component the ledger
did not name, never rename an icon, never add a layout fact that neither a ledger row nor a grill
decision holds, and never take a layout fact from repo recon.

**`#` links a work item; `!` links a pull request.** They are separate ID namespaces on this
tracker, so `#<n>` before anything that is not a work-item id silently links an unrelated ticket.
Write a PR as `!<n>` or as the full markdown link in
[`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md) §2, and never put `#`
in front of a Figma node id, a scorecard element number, a state id or a count.
`../_shared/fidelity-ledger.md` §3 already writes its screenshot block this way — copy that block
as written.

## Project facts

Every project-specific value comes from the **project adapter** at
`<repo-root>/.claude/project/adapter.md` → `## Repo` → `### Azure DevOps`: the organisation,
the **work-item project** the items live in, the **work-item type** to create them as, and the
**title prefixes**. Verify commands come from the same adapter's `## Commands` table. Read it
before the first MCP call and hardcode none of it here.

**Abort** if the adapter is missing, or if its `Tracker:` line is anything other than
`azure-devops` (an absent line means `github`). Guessing an organisation or a project does not
error — it writes work items somewhere nobody is looking, or returns an empty result that
reads like a story with no children.

`[SPEC]`, `[TASK]`, `[FINDINGS]` and `[BUG]` below are **shorthand for the adapter's *Title
prefixes* row**, written out for readability. If that row names different prefixes, they win —
here, and in every title filter this skill applies. On this tracker the prefix is the *only*
thing separating one kind of child from another, since all four are the same work-item type
under the same parent — so a filter that reads the wrong prefix returns an empty set, not an
error.

## Pending mode

The adapter is in Pending mode when at least one of its sections has, as its whole body, the line
`Pending: this repo has no code yet. Run /<plugin>:setup again after the first code lands.`. When it is, print this line before step 1:

> Pending mode: this repo has no code yet, so the adapter's command and verify sections wait for the first code. This is expected and does not block this step.

and this line after the final print's last line:

> Next: after the first code lands, run /ado-workflow:setup again to leave Pending mode.

Step 4 and the template's **Verify** line change as stated there. A filled adapter prints neither
line and slices as usual.

## Readiness: the ADO MCP server

Requires the Azure DevOps MCP server (`mcp__ado__*` tools), except with a `<spec-file>` and
`--out`, which call no MCP tool and skip this section.

**Before starting:**

1. Check memory — the server may already be recorded as configured for this project.
2. If not in memory, probe: call `mcp__ado__core_list_projects` with `top: 1`.
   - Responds → proceed; save to memory: `ADO MCP active for this project`.
   - Fails → set it up. See [`ado-mcp-setup.md`](../references/ado-mcp-setup.md). **Read it
     before concluding the server is missing** — a probe failure has two causes, and the
     likelier one is a server running correctly under the wrong key, which this probe cannot
     distinguish from no server at all.

## Process

### 1. Resolve the SPEC

The argument is a `[SPEC]` work-item URL or id, or a `<spec-file>` — **mandatory**. Strip query
strings. If no argument is passed, ask the user for one; never guess.

Fetch it with `mcp__ado__wit_work_item` (`action: "get"`), passing `expand: "relations"` and **no** `fields`
filter — the two are mutually exclusive, and a `fields` filter silently suppresses the
relations the next steps walk (see [`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md)
§4). Verify the work-item type matches the adapter's and the title starts with `[SPEC]`. If
not, abort.

From a `<spec-file>`, read the file instead: the `id:` and `rev:` lines, then the title, which must
start with `[SPEC]`, then the body. Abort if either header line is missing.

Record the spec's **revision** — the work item's `rev` field, or the file's `rev:` line. The
template's ledger pointer names it.

### 2. Check for existing `[TASK]`s

Skipped with `--out`: there is no parent to read.

Take the parent work item from the `[SPEC]`'s `Hierarchy-Reverse` relation and fetch its
`Hierarchy-Forward` children — the spec's **siblings**. If any sibling title starts with
`[TASK]`, list them and ask:

```
[TASK]s already exist under this parent. Continue and add more? (yes / no)
```

On `no`, stop.

### 3. Ground in current code state

Read every file listed under the spec's `## Critical files & areas`. This grounds the seam
decision in what the code looks like **now**: a spec can be days or weeks old, and `to-spec`'s
UPDATE mode may have enriched it since. The spec's own prose is a record of decisions, not a
report on the current tree.

When the spec body starts with a `Base branch:` line (`to-spec`'s template), the code the spec builds
on is on that branch, not on the default branch. Run `git fetch origin <base>` and read each file as
it stands at `origin/<base>` (`git show origin/<base>:<path>`), not from the working tree.

The spec carries no splitting advice to read — it stopped carrying any, because a spec always
produces at least one `[TASK]` and the cut is decided here against real code.

Read the spec's `## Fidelity ledger` section if present. Every slice whose `## Worker context`
will carry **User-visible: y** takes the rows for its own elements **by reference**: its
`## Fidelity ledger (in scope)` section names each row by Element and States and copies none of
its cells, then adds the screenshot blocks and node blocks those rows need (see the template). A
row belongs to exactly one slice; a row two slices both touch is the signal the seam is wrong, not
a licence to duplicate it.

Read the brief named in the spec's pin line as well. The screenshot blocks carry the PNG paths
`../_shared/fidelity-ledger.md` §3 names, so confirm each of those PNGs is on disk before the
task cites it.

Read the spec's `## Design reference` section if present: one row per design image, with its path,
its design node link and its use, then the overrides. Confirm each image is on disk at its path,
resolved against `<repo-root>`, before any `[TASK]` is created. A missing image is a stop: name its
path and its node link, so the human can export it to that path again and run this skill again.
Every **User-visible: y** slice whose screens an image shows takes that image in its
`## Design reference (in scope)` section (see the template). Unlike a ledger row, one image can go to
more than one slice.

Read the spec's `## Readiness` section if present. Route each item to the place `work-on-spec`
already reads, by class:

- **Missing context** given in the section goes into the owning slice's `## What to build` or
  `## Worker context`.
- **Credential or access** becomes an unchecked line in the `## External steps` of the slice that
  first needs it.
- **External dependency** that is a work item becomes an entry in that slice's `## Blocked by`;
  one that is not a work item becomes an `## External steps` line.
- **Ambiguous acceptance criterion** becomes a decision stated in the slice body, in
  `## What to build` or in the criterion itself, using the sharpened wording the section recorded.
- An item marked `deferred` or `open` is carried into no slice as a fact. Name it when the slice
  list is presented in step 5 so the human sees it.

Do not paste the section into any `[TASK]`.

### 4. Decide where to cut

Apply [`_shared/spec-splitting-seams.md`](../_shared/spec-splitting-seams.md) — the normative
list of seams, including the ~5-acceptance-criteria size seam. The seams alone set the number of
work items; there is no cap.

That document decides *where*, not *whether*. Resolve it to a concrete slice list:

- **A seam applies** → one `[TASK]` per slice, in dependency order, each carrying a `Blocked by`
  edge to the slices it needs.
- **No seam applies** → **exactly one `[TASK]`** covering the whole spec, `Blocked by: None`.
  This is a normal, common outcome — not a fallback and not a failure. There is no verdict to
  print, nothing to plan-mode into, and no path through this skill that creates zero `[TASK]`s.

**In Pending mode** the adapter's `## Commands` and `## Verify ladder` have no L2 command to copy,
so the slices split around the slice that creates one:

- The **scaffold `[TASK]`** is the slice that creates the stack. It comes first, and its `## Worker context` → **Verify** line names the L2 command that slice itself creates. It is a `[TASK]` like any other, because the prefix is what makes it pickable.
- Every other `[TASK]` is `Blocked by` the scaffold `[TASK]`. Its **Verify** line says verify is the adapter's `## Verify ladder` L2 at run time, and carries no copied command.

### 5. Present the slice list

Print:

```
Proposed [TASK]s:
1. [TASK] <title>
   Scope: <2–3 lines>
   Blocked by: <#id from this list, or "None">
   Covers AC: <numbers from the SPEC>
   Verify: <Pending mode only: the scaffold's own L2 command, or "adapter L2 at run time">
2. ...

Approve? (approve / edit / abort)
```

- `approve` → proceed to step 6.
- `edit` → conversational mode; adjust titles / scope / blockers / coverage until the user
  re-approves. Merging every slice into one is a legitimate edit; deleting them all is not.
- `abort` → stop.

A one-slice list is presented the same way, as a single numbered entry. Do not editorialise
about it being unsplit.

With `--out`, print the list without the `Approve?` line and go straight to step 6. The files are
what the human reviews, and they can be edited in place.

### 6. Author and create the `[TASK]`s

Author each description per the template below, applying the authoring invariants in
[`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md) — angle-bracket
escaping (§1) matters here as much as on the spec, since `[TASK]` scopes routinely name
components and generic types.

**With `--out`, the rest of this step is one write per `[TASK]`**: `<dir>/task-<k>.md`, where `k`
counts the slices in dependency order from 1, holding the title (the `[TASK]` prefix followed by
the slice title) on the first line, one blank line, then the body verbatim. Nothing else in this
step runs — no create, no link, no assignment — and a `## Blocked by` entry names the blocking
slice's title in place of an id. Then go to step 7.

Otherwise, for each approved `[TASK]`, **in dependency order** (so blockers reference real ids):

- `mcp__ado__wit_work_item_write` (`action: "create"`):
  - `project`: the adapter's **work-item project** (same as the spec's)
  - `workItemType`: the adapter's **work-item type**
  - `title`: the `[TASK]` prefix followed by the slice title
  - `description`: the authored body
  - `System.IterationPath`: inherit from the parent work item
- **Parent link — a separate call, never `System.Parent` at creation** (§3). Link each `[TASK]`
  as a child of **the parent work item**, i.e. a **sibling of the `[SPEC]`, not a child of it**.
  All parent links batch into one `wit_work_item_link_write` (`action: "link"`) call.
- Add a `Related` link from each new `[TASK]` back to the `[SPEC]` (`type: "related"`).
- **Verify** each `[TASK]` appears as a `Hierarchy-Forward` child of the parent before
  reporting (§5).
- Assign each `[TASK]` to the current user (§6).

Hierarchy and the `Related` link are not decoration: `../_shared/ado-eligibility.md` walks
spec → parent → siblings to find a spec's tasks at all, and filters them by the `Spec: #<id>`
line or that `Related` link. A `[TASK]` parented to the spec, or created without either
back-reference, is invisible to every downstream skill.

#### The `[TASK]` body template

<!-- String contract: this template is the NORMATIVE copy of the `[TASK]` body contract. It is
the sole writer of the `Spec:` line and of the `## External steps`, `## What to build`,
`## Worker context`, `## QA notes`, `## Fidelity ledger (in scope)`,
`## Design reference (in scope)`, `## Acceptance criteria` and `## Blocked by` headings, plus the
two "None…" sentinel phrases below.
`../_shared/ado-eligibility.md` parses the `Spec:` line,
`## External steps` and `## Blocked by` verbatim; `next-task-to-implement` reads them through
it; `work-on-spec` consumes `## Worker context` and `## QA notes` when it briefs a `spec-worker`,
and its Loop step 6 and `spec-worker` mandate 3 key on the two `(in scope)` headings.
Reword a heading or a sentinel here and you must change it in every one of them. -->

<task-template>

Spec: #<spec-id>

## External steps

In-session manual actions Claude cannot perform (env config, copy approval, RPC tweaks, prod
verification, etc.):

- [ ] <step>

Or "None — fully implementable from the editor." <!-- parsed verbatim — do not reword -->

## What to build

A concise description of this vertical slice. End-to-end behavior, not layer-by-layer
implementation.

## Fidelity ledger (in scope)

For **User-visible: y** slices whose `[SPEC]` carries a `## Fidelity ledger`. The section points
at the spec's rows and copies none of their cells. In order:

- The pointer line, exactly this shape:
  `Rows: [SPEC] #<spec-id> rev <rev> → ## Fidelity ledger`
  with the revision recorded in step 1.
- The spec's pin line, copied character for character.
- One bullet per in-scope row, `<Element> — <States>`, each spelled as the spec's cells spell
  them.

Then, under the list:

- The sentence from `../_shared/fidelity-ledger.md` §3 above the screenshot blocks, then one
  screenshot block per in-scope state, copied from §3 as written — the local PNG path, the pinned
  Figma node link and the `Scorecard element` line.
- The sentence from `../_shared/fidelity-ledger.md` §4 above the node blocks, then one node block
  per element id in the `Source` cell of each row whose Decision is not `DS as-is`, per §4 — the
  `get_design_context` read on that element node, plus `get_variable_defs` where the row's Tokens
  cell names a bound variable.

Omit the whole section for a slice with no ledger rows.

## Design reference (in scope)

For **User-visible: y** slices whose `[SPEC]` carries a `## Design reference`. The section points at
the spec's overrides and copies none of them. In order:

- The pointer line, exactly this shape:
  `Images: [SPEC] #<spec-id> rev <rev> → ## Design reference`
  with the revision recorded in step 1.
- The sentence: "Read every image below as an image before implementing. The overrides in the
  spec's `## Design reference` that name these images apply."
- One block per image whose screens this slice builds, each value copied from the spec's row, one
  paragraph per line so the three do not run together:

  Image: `.claude/briefs/<ticket>/screenshots/<image-id>.<ext>`

  Design node: <the node link, or `no link`>

  Use: <the row's Use cell>

The path is repo-relative in a tracker `[TASK]` and in a `--out` file alike. Omit the whole section
for a slice that uses no image.

## Worker context

Deliberately slim, and **slice-local only** — facts that belong to this slice and cannot drift:

- **Verify**: the exact commands, taken from the adapter's `## Commands` table (L2 test command;
  L3 boot/screenshot command when user-visible). When the adapter holds the `Pending:` literal
  there is nothing to copy: the scaffold `[TASK]` names the L2 command it creates, and any other
  `[TASK]` says verify is the adapter's `## Verify ladder` L2 at run time, with no command.
- **User-visible**: y/n — y means the verify ladder's L3 applies.

Whatever prior art the `[SPEC]` points this slice at is an **engineering** source only; never a
layout-fact source (`../_shared/fidelity-ledger.md` §2 rule 9).

## QA notes

2–3 lines for the human QA pass: what to do in the running app, what they should see, one edge
case worth poking. These are **context for the QA pass, not the pass itself** — `manual-qa`
composes the pass from the branch later and lets the diff overrule them — so write each as
"start from X, then …", naming the state to be in before the action.

## Acceptance criteria

- [ ] <criterion>
- [ ] <criterion>
- [ ] (User-visible: y tasks) One checkbox per scorecard row and per polish-checklist item in this
  slice's scope, each carrying its pass condition verbatim, per `../_shared/fidelity-ledger.md`
  §5 — and where the file the adapter's `Fixed scorecard` row names has no `## Scorecard` for this
  ticket, or the adapter registers no such row, the derived rows that section specifies, never
  another ticket's scorecard. Where there is no polish checklist for this ticket, say so in the
  final print rather than writing one.
- [ ] (User-visible: y tasks) A row whose Decision or Instruction says the element is not built
  takes the `absent from the app` form, per `../_shared/fidelity-ledger.md` §5:
  `pair <state-id> vs app — absent from the app — <Element> — <the row's Layout facts, verbatim>`
- [ ] (tasks with a `## Design reference (in scope)` section) One checkbox per image in that
  section:
  `image <path> vs app — the app's screenshot matches the image, apart from the spec's overrides that name it`

## Blocked by

- #<task-id> <title>

Or "None — can start immediately." <!-- parsed verbatim — do not reword -->

</task-template>

**Why `## Worker context` stays this slim.** No file inventories, no architecture, no module
shapes, no prior-art tours — all of that stays on the `[SPEC]`, and a worker reads it there.
This is the deliberate difference from the GitHub sibling `to-prd-tasks`, which does put real
paths in the issue: a GitHub issue's parent PRD is frozen once its children are written, but
`to-spec`'s **UPDATE mode mutates a spec after its `[TASK]`s exist**. Anything a task restates
from the spec can therefore go stale silently, with nothing anywhere to detect the divergence.
A verify command, a user-visible flag and QA steps are the exceptions: they describe this slice,
not the architecture, so the spec changing underneath them cannot falsify them.

The fidelity ledger rows stay on the `[SPEC]` for the same reason, and the `[TASK]` names them by
Element and States only. So do the `## Design reference` overrides: the `[TASK]` names the images
and says which overrides apply, never what they say. The pointer's revision is what lets a reader
recover the rows as they stood when the slice was cut: `mcp__ado__wit_work_item` reads a work item
`asOf` a point in time, and its revision history lists every earlier body.

**Sprint plan row.** When the `[SPEC]` carries `## Readiness` with no item marked `open`, the
`[TASK]`s were created (not written with `--out`), and a sprint plan file exists at the root of
the projects directory, ask whether to set this spec's row to `runnable`. The row states are
`planned`, `grilled`, `runnable`, `running`, `ran`, `done`, `blocked` and `needs-human`. Set it
only after a yes. When there is no plan file, or the section has an open item, say nothing about
it.

### 7. Report

Filter: `../_shared/final-prints.md`. §5 showed the slice list and the human approved it; the `[TASK]`s are now children on the board in dependency order. Listing them back is the same list a third time.

```
Done — <k> tickets created.
/ado-workflow:work-on-spec <spec-id>
```

In Pending mode the Pending mode end line follows the last line of the print.

With `--out`, the print is one line, and no `work-on-spec` line follows it — no ids exist to run
against:

```
<k> task bodies written: <dir>
```

**No per-`[TASK]` ids, titles or URLs, and no URL at all** — the `[SPEC]` the human already has open carries every one of them. The count stays because it is the one fact the approval gate could not: how many actually landed.

The hierarchy verification in §6 is **not** this print and is not trimmed by it — that is spoken as each child lands, and a `[TASK]` that failed to parent is an escalation that gets its own line here, above the command.

The handoff is `work-on-spec`, the orchestrated loop over the whole `[SPEC]` — the same shape `to-prd-tasks` → `work-on-prd` has on the GitHub side. `/ado-workflow:next-task-to-implement` is still the right command when a human wants one ticket picked rather than the run driven, but it is theirs to reach for, not the default this skill points at.

## Stops here

Do not modify the `[SPEC]` or the parent work item. The only state change this skill makes is
creating `[TASK]` work items — which it always does, at least one — or, with `--out`, writing
their files.

**This skill never enters plan mode**, on any path. There is no verdict, no monolithic
outcome, and no branch that hands the session a spec to plan directly; planning happens per
`[TASK]`, in the session that implements it.
