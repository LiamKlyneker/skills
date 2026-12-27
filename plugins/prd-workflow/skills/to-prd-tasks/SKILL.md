---
name: to-prd-tasks
description: Break a plan, spec, or PRD into independently-grabbable issues on the project issue tracker using tracer-bullet vertical slices. Use when user wants to convert a plan into issues, create implementation tickets, or break down work into issues.
---

# To PRD Tasks

Break a plan into independently-grabbable issues using vertical slices (tracer bullets).

The issue tracker and triage label vocabulary should have been provided in context — ask the user to share them if not.

Hard rules 5–9 of `../_shared/fidelity-ledger.md` §2 apply to every issue body this skill writes:
never translate a ledger fact into a utility class, never name a DS component the ledger did not
name, never rename an icon, never add a layout fact that neither a ledger row nor a grill decision
holds, and never take a layout fact from repo recon.

## Pending mode

The adapter is in Pending mode when at least one of its sections has, as its whole body, the line
`Pending: this repo has no code yet. Run /<plugin>:setup again after the first code lands.`. When it is, print this line before step 1:

> Pending mode: this repo has no code yet, so the adapter's command and verify sections wait for the first code. This is expected and does not block this step.

and this line after the final print's last line:

> Next: after the first code lands, run /prd-workflow:setup again to leave Pending mode.

Step 3 and step 4 change as stated there. A filled adapter prints neither line and slices as usual.

## Titles

Every child issue is titled `[TASK] <the title>`.

`[TASK]` is **shorthand for the adapter's *Title prefixes* row** at
`<repo-root>/.claude/project/adapter.md`, written out for readability. If that row names a
different prefix, it wins. Nothing filters on it — the sub-issue link is what makes a child a
child — so the prefix is a human scanning convention: it tells a planned slice from a triaged
bug at a glance in the issues tab. Prefix every issue you publish, including one you add to a
PRD later.

## Process

### 1. Gather context

Work from whatever is already in the conversation context. If the user passes an issue reference (issue number, URL, or path) as an argument, fetch it from the issue tracker and read its full body and comments.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Issue titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

### 3. Draft vertical slices

Break the plan into **tracer bullet** issues. Each issue is a thin vertical slice that cuts through ALL integration layers end-to-end, NOT a horizontal slice of one layer.

<vertical-slice-rules>
- Each slice is a vertical cut through every relevant layer (schema, API, UI, tests). Slices are NOT horizontal layers.
- Default to BUNDLE multiple tracer bullets into one issue when they fit **one fresh worker session**: a single context window, a single commit, a single verify pass. (The PR unit is the PRD branch — `/work-on-prd` maintains one PR per PRD — so "would it land as one PR" is NOT a sizing seam.) Only split when one of these seams applies:
  1. HITL gate in the middle (one bullet needs the user to do something outside the editor before the next bullet can start)
  2. Expand/contract migration flagged in the PRD's `## Migration risk` section (split into expand → cutover, plus contract if the PRD mentions removing legacy)
  3. Different code areas with zero touch overlap (e.g. backend schema + unrelated frontend copy change in the same PRD)
  4. Bundled AC count would exceed ~5 — the concrete proxy for "too big for one worker" (split on the most natural seam)
  5. Prefactoring: a refactor that would make the feature bullets trivial becomes its own leading slice ("make the change easy, then make the easy change"), listed as `Blocked by` for the slices it unblocks.
- Every boundary between two slices cites its reason: one of the five seams above, the UI primitive exception below or one of its split signals, the scaffold split in Pending mode, or a placement rule in this step that forces it. Merge across a boundary that has no named reason.
- Splitting with a `Blocked by` edge is cheap in orchestrated mode (an in-PRD blocker is satisfied as soon as its commit lands on the PRD branch). That settles doubt about **size** only: when you cannot tell whether the bundle fits under the ~5 AC limit, chain two issues instead of writing one big one. A bundle clearly within the limit is not in doubt, and any other doubt resolves to BUNDLE.
- A completed issue = one commit on the PRD branch that passes verify on its own. It does NOT need to be independently demoable — but it MUST be independently verifiable: the orchestrator judges each worker report in isolation, and a failed issue discards the whole bundle's uncommitted work.
- Bundle schema + RPC + consumer together by default so prod is never half-wired. Only split when the PRD's `## Migration risk` section explicitly flags expand/contract.
- **UI primitive exception (the one exception to vertical slicing):** treat UI primitives as if they ship from a UI library. The ⚠️/❌ rows in the PRD's `## UI Primitives` section go into **one primitives slice by default**, published first, and are never improvised inside a feature slice. Every feature slice is `Blocked by` whichever primitives slice(s) carry the primitives it consumes. This is a deliberate horizontal slice — it gives primitive API design a worker session with no other job, which the loop can route to a heavier model tier (`../_shared/model-effort-heuristics.md`), and a commit of its own.
  - A row whose **Home** is "colocated with its one consumer" has not earned shared status. It goes into the feature slice of that consumer, never into a primitives slice, and gets no issue of its own.
  - A primitive gets its own slice only when one of these split signals applies:
    1. **Size** — the grouped primitives slice would exceed ~5 acceptance criteria, the same proxy as seam 4 (split on the most natural grouping)
    2. **Brownfield extraction** — a ⚠️ row that extracts an inline/ad-hoc implementation out of feature code into a shared primitive. It edits code that works today, so it carries regression risk
    3. **Large API** — a ❌ row homed in the project's shared UI lib whose API surface has several variants/states. This is the case the exception exists for
    4. **Blast radius** — a primitive you expect to be hard is not bundled with easy ones, because a failed issue discards the whole bundle's uncommitted work
  - Trivial one-off styling tweaks stay bundled; this exception is scoped to *shared primitives that must be built or have their API changed/extracted*. Everything non-UI keeps the bundling rules above.
</vertical-slice-rules>

Read the PRD's `## UI Primitives` section if present (row schema: `../_shared/ui-manifests.md`). Place each ⚠️/❌ row by its **Home** and the split signals, per the UI primitive exception in `<vertical-slice-rules>`.

Read the PRD's `## Migration risk` section if present. For each entry there:
- If the PRD's `## Implementation Decisions` mentions removing/dropping the legacy column/RPC afterward, generate a 3-part split (expand → cutover → contract).
- Otherwise generate a 2-part split (expand → cutover).

Read the PRD's `## Data & Access` section if present. For each ⚠️ row (an operation with a missing/wrong access policy, or a mis-scoped client):
- The access-policy change must land **in the same slice as — or as a `Blocked by` of — the slice that first introduces that operation**, never a slice later. A user-scoped write with no policy is silently denied, so the write and its policy cannot ship apart.
- This matters most for a **new operation on an already-used store** (e.g. the first update or delete on something only ever read from and appended to): there's no creation step to hang the policy off, so it's easy to slice the write into a feature issue and lose the policy entirely. Call it out explicitly in that issue's acceptance criteria (see the `## Acceptance criteria` note in `../references/task-body.md`).
- ✅ rows need nothing — they're already covered.

Read the PRD's `## Fidelity ledger` section if present. Every slice marked **User-visible: y**
carries the rows for its own elements into its `## Fidelity ledger (in scope)` section, plus the
screenshot blocks and source slices those rows need (see `../references/task-body.md`). A row belongs to exactly one
slice; a row two slices both touch is the signal the seam is wrong, not a licence to duplicate it.

Read the PRD's `## Project gates` section if present — one sub-section per extra gate this project registers in its adapter, each carrying that gate's table. Slice its ⚠️ rows the same way: the fix lands **in, or as a `Blocked by` of**, the slice that first introduces the offending operation, never a slice later. A gate row that resolves in another repo becomes a cross-repo dependency, listed under the slice's `## External steps` or `## Blocked by` as appropriate. Never assume which gates exist — the PRD section and the adapter registry are the only sources.

Read the PRD's `## Readiness` section if present. Route each item to the place the loop already reads, by class:

- **Missing context** given in the section goes into the owning slice's `## What to build` or `## Worker context`.
- **Credential or access** becomes an unchecked line in the `## External steps` of the slice that first needs it.
- **External dependency** that is a ticket becomes an entry in that slice's `## Blocked by`; one that is not a ticket becomes an `## External steps` line.
- **Ambiguous acceptance criterion** becomes a decision stated in the slice body, in `## What to build` or in the criterion itself, using the sharpened wording the section recorded.
- An item marked `deferred` or `open` is carried into no slice as a fact. Name it in the step 4 quiz so the human sees it.

Do not paste the section into any child.

**In Pending mode** the adapter's `## Verify ladder` has no L2 command to copy, so the slices split
around the slice that creates one:

- The **scaffold slice** is the slice that creates the stack. It comes first, and its `## Worker context` → **Verify** line names the L2 command that slice itself creates.
- Every other slice is `Blocked by` the scaffold slice. Its **Verify** line says verify is the adapter's `## Verify ladder` L2 at run time, and carries no copied command.

While drafting each slice, also gather its `## Worker context` and `## QA notes` (see `../references/task-body.md`): explore the codebase for the real file paths, scoped `CONTEXT.md`s, and prior-art examples the slice needs; take verify commands from the **project adapter** at `<repo-root>/.claude/project/adapter.md` (never hardcode them) — a gate row's own trigger text, as the adapter's *Commands* table states it, decides which slice carries that row, and the slicer copies the row into a slice only when the trigger matches that slice; mark **User-visible: y/n** (y = app boot + screenshot verification applies). These two sections are what let an isolated orchestrated worker (`/work-on-prd`) implement the slice without plan mode — vague pointers here mean a blind worker there.

#### Merge pass

Run this once the draft is complete, before the quiz. It re-tests the reason each boundary cites against the finished slices, and catches the ones that do not survive a second look: "different code areas" where the two slices in fact touch the same files, or a size split whose two halves together are clearly within the limit.

Take each pair of slices that share a code area or are joined by a `Blocked by` edge, and merge the pair only when **all** of these hold:

- No named reason still separates them: none of the five seams (a leading prefactor slice stays separate), not the UI primitive exception or one of its split signals, not the scaffold split in Pending mode, and no placement rule in this step.
- The merged slice is clearly within the ~5 AC limit. A borderline pair stays chained.
- The merge creates no cycle in `Blocked by`.

The pass has no target count. Never aim at a number of issues: a target makes you merge past the limits above.

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each slice, show:

- **Title**: short descriptive name
- **External steps**: any in-session manual actions required (or "None")
- **Blocked by**: which other slices (if any) must complete first
- **User stories covered**: which user stories this addresses (if the source material has them)
- **Separate because**: the seam, split signal or other named reason that keeps this slice apart from its neighbours
- **Bundled bullets**: when a slice bundles multiple tracer bullets, list them so the user can sanity-check the grouping
- **Verify** *(Pending mode only)*: the scaffold slice's own L2 command, or "adapter L2 at run time" for every other slice

Ask the user:

- Does the granularity feel right (too coarse / too fine), and does each **Separate because** reason hold?
- Are the dependency relationships correct?
- Should any slices be merged or split further?
- *(Pending mode)* Is the scaffold slice first, does it name the right L2 command, and is every other slice blocked by it?
- Are the bundles grouped sensibly, and any expand/contract splits aligned with the PRD's `## Migration risk` section?

Iterate until the user approves the breakdown.

### 5. Publish the issues to the issue tracker

For each approved slice, publish a new issue to the issue tracker, titled `[TASK] …` per `## Titles` above. Write the body per `../references/task-body.md` (below). Apply the `ready-to-start` triage label to record the issue as filed-and-unclaimed (label vocabulary is normative in `work-on-prd`'s `## Label vocabulary`). What makes it pickable is the sub-issue link to the PRD, not the label — nothing in the pick path reads a label.

Publish issues in dependency order (blockers first) so you can reference real issue identifiers in the "Blocked by" field.

#### Link each child to the PRD as a native sub-issue

Right after creating a child, link it to the parent PRD as a **native GitHub sub-issue**, and
confirm the link landed before you create the next child. Three calls per child:

```bash
# 1. Resolve the child's INTERNAL numeric id — not its issue number
id=$(gh api repos/<owner>/<repo>/issues/<child-number> --jq .id)

# 2. Write the link
gh api repos/<owner>/<repo>/issues/<prd-number>/sub_issues -X POST -F sub_issue_id="$id"

# 3. Read the PRD's sub-issues back and confirm <child-number> is in the list
gh api repos/<owner>/<repo>/issues/<prd-number>/sub_issues --jq '.[].number'
```

**`sub_issue_id` takes the internal numeric issue `id`, never the issue number.** There are
three plausible-looking values for one issue and only one of them works:

| Value | Where it comes from | What happens |
|---|---|---|
| **Internal numeric `id`** | `gh api repos/<owner>/<repo>/issues/<n> --jq .id` | correct — the only one the endpoint accepts |
| Issue number (`<n>`) | the thing you have in hand | bare `404 Not Found` — **indistinguishable from "that issue does not exist"** |
| GraphQL `node_id` | `gh issue view <n> --json id` | wrong value; the `id` field there is the base64 node id, not the REST `id` |

So when a link call 404s, suspect this before you suspect a missing issue — that is the
failure mode a cold session hits once per install.

Two rules, both non-negotiable:

- **Verify every link after writing it** (step 3 above) and say so out loud — print a line per
  child naming the child and that it now appears under the PRD. `POST` succeeding is not
  evidence the child is parented; reading the PRD's sub-issue list back is. **The link is the
  only thing discovery reads** (`../_shared/prd-eligibility.md`), and the body carries no
  `## Parent` section to fall back on — there is no text-search safety net, so a silently failed
  link is an invisible child.
- **Write links one at a time — never fan them out.** Create → link → verify one child, then
  start the next. GitHub warns that creating or removing sub-issues "too quickly" trips
  secondary rate limiting, and publishes no threshold to aim under.

Use `gh api` for this. Do **not** use `gh issue create --parent`: that flag needs
`gh >= 2.94.0`, this machine runs `2.89.0`, and `gh api` works on both.

Write each body per `../references/task-body.md` — the **core** sections, plus the **fidelity**
sections for a User-visible slice whose PRD carries a `## Fidelity ledger`. That file is the
normative writer for every heading and sentinel the loop parses; do not restate the template here.

Once all child issues are published, transition the parent PRD's triage label from `needs-triage` to `ready-to-start` (it has now been broken down and is ready to be picked up). Do NOT close the parent issue or modify anything else about it.

**Sprint plan row.** When the PRD carries `## Readiness` with no item marked `open`, and a sprint plan file exists at the root of the projects directory, ask whether to set this PRD's row to `runnable`. The row states are `planned`, `grilled`, `runnable`, `running`, `ran`, `done`, `blocked` and `needs-human`. Set it only after a yes. When there is no plan file, or the section has an open item, say nothing about it.

### 6. Final print

Filter: `../_shared/final-prints.md`. The slice list was approved in step 4 and the issues are now on the board — printing them back is the same list a third time.

```
Done — <k> issues created.
/prd-workflow:work-on-prd #<prd-number>
```

**No per-issue numbers, titles or urls, and no url at all** — the PRD the human already has open now carries every child as a sub-issue. The count stays because it is the one fact the approval gate could not tell them: how many actually landed.

The per-child link confirmation from *Link each child to the PRD* is **not** this print and is not trimmed by it — that is verification during the run, spoken as each link lands, and a child whose link failed is an escalation that gets its own line here.
