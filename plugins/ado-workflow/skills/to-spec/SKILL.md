---
name: to-spec
description: Lock the current grill session into a `[SPEC]` work item on Azure DevOps, as a child of the work item that was grilled. Use after a grill to publish the engineering decisions that were locked.
---

# To Spec

Take the current grill session and codebase understanding and publish them as a `[SPEC]` work
item on Azure DevOps, as a child of the work item being grilled. Do NOT interview the user —
synthesize what you already know.

If no grill discussion is detected in conversation context, abort with: `No grill discussion
detected. This skill publishes a grill that already happened — it does not run one. Have the
design/engineering interview for the work item first, then invoke this skill again.`

The `[SPEC]` is **engineering-only**. Product owns the parent work item; never restate product
scope here.

**Every skill in this plugin is namespaced**, on every route — installed from the
marketplace or loaded with `claude --plugin-dir`: `/ado-workflow:to-spec`,
`/ado-workflow:to-spec-tasks`, and so on. Only a bare symlink into a config's `skills/`
directory — the pre-plugin route — gives the unprefixed `/to-spec`. Unprefixed names below are
shorthand for whichever form your route provides.

## Project facts

Every project-specific value comes from the **project adapter** at
`<repo-root>/.claude/project/adapter.md` → `## Repo` → `### Azure DevOps`: the organisation,
the **work-item project** the items live in, the **work-item type** to create them as, and the
**title prefixes**. Read it before the first MCP call and hardcode none of it here.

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

## Readiness: the ADO MCP server

Requires the Azure DevOps MCP server (`mcp__ado__*` tools).

**Before starting:**

1. Check memory — the server may already be recorded as configured for this project.
2. If not in memory, probe: call `mcp__ado__core_list_projects` with `top: 1`.
   - Responds → proceed; save to memory: `ADO MCP active for this project`.
   - Fails → set it up. See [`ado-mcp-setup.md`](../references/ado-mcp-setup.md). **Read it
     before concluding the server is missing** — a probe failure has two causes, and the
     likelier one is a server running correctly under the wrong key, which this probe cannot
     distinguish from no server at all.

## Pending mode

The adapter is in Pending mode when at least one of its sections has, as its whole body, the line
`Pending: this repo has no code yet. Run /<plugin>:setup again after the first code lands.`. When it is, print this line before step 1:

> Pending mode: this repo has no code yet, so the adapter's command and verify sections wait for the first code. This is expected and does not block this step.

and this line after the final print's last line:

> Next: after the first code lands, run /ado-workflow:setup again to leave Pending mode.

Nothing else changes: the `[SPEC]` is written the same way. A filled adapter prints neither line.

## Modes

- **CREATE** (default) — no `[SPEC]` exists under the lead work item → author a new one.
- **UPDATE** — a `[SPEC]` already exists → **enrich it in place**. This lets a spec accrue
  detail across multiple grills instead of spawning a rival spec under the same parent.

### UPDATE mode rules

1. Fetch the existing `[SPEC]` and read its **full current body** first.
2. Do a **section-aware merge**: replace only the sections *this grill produced*; leave every
   other section byte-intact. Don't reflow, reorder, or re-tone untouched prose.
3. Replace a section's body **in place under its exact existing heading** — never rename,
   remove, duplicate, or re-level a heading. If a template section doesn't exist yet and this
   grill produced content for it, insert it in template order.
4. `## Critical files & areas` and `## Open Questions` **accumulate** — merge new entries in,
   and only drop an existing one when this grill explicitly supersedes it. Narrative sections
   this grill owns are replaced wholesale.
5. Update the trailing generation line to note the additional pass; leave assignment, state,
   iteration, and links untouched.
6. Escaping still applies — see [`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md)
   §1. A `wit_work_item_write` (`action: "update"`) body has no `format` flag, so an unescaped token that survived
   CREATE gets stripped now.
7. **Merge `## Fidelity ledger` rows by `Element` + `States` key, later grill wins.** A row whose
   key already stands in the spec is replaced wholesale by the newer row — every column, including
   Decision. A row with a new key is appended. A row the newer grill did not cover is left
   byte-intact. Never merge two rows into one and never keep two rows under the same key. Rule 3
   protects the `## Fidelity ledger` heading itself like any other: merge the rows under it, never
   rename or re-level it.
8. **Re-emit the whole ledger as HTML `<table>` markup on every UPDATE**, per the emission rule in
   step 4 below. `action: "update"` has no `format` flag and falls back to HTML, so a merged body
   that carries a markdown pipe table loses the table.

9. **Merge `## Readiness` by class, later block wins.** When a `## Readiness` block is in the
   conversation, add the section if the spec has none, in template order. When the spec already
   carries one, replace the sub-list of each class the new block covers and leave the other
   classes byte-intact. Without a block in the conversation, leave an existing `## Readiness`
   untouched. The body goes through `action: "update"` as HTML, so re-emit the whole section on
   every UPDATE as `<ul>`/`<li>` markup, per the emission rule in step 4.
10. **Merge `## Design reference` rows by Image path, later grill wins**, the way rule 7 merges
    ledger rows. Its overrides accumulate like rule 4's sections: drop one only when this grill
    supersedes it. Re-emit the whole section as HTML on every UPDATE, per the emission rule in
    step 4. When this grill brings a brief's `## Fidelity ledger` to a spec that carries
    `## Design reference`, the ledger replaces that section, heading and all, and the final print
    names the replacement as a deviation. When this grill used screenshots only and the spec
    already carries a ledger, write no `## Design reference`, and print a deviation that names the
    images not carried.
11. **Leave the `Base branch:` line byte-intact** unless this grill settled a different base. Then
    replace the line, or remove it when the work no longer stacks. A grill that settles stacked
    work on a spec with no line adds it, as step 4 places it.

UPDATE mode stays useful after `to-spec-tasks` has run: a spec that keeps absorbing detail is
what keeps the `[TASK]` bodies slim, because they point at the spec instead of restating it.

## Hard rules

Hard rules 5–9 of `../_shared/fidelity-ledger.md` §2 apply to the `[SPEC]` body: never translate a
ledger fact into a utility class, never name a DS component the ledger did not name, never rename an
icon, never add a layout fact that neither a ledger row nor a grill decision holds, and never take a
layout fact from repo recon.

Two further rules govern how a grill decision reaches this body.

**A container decision is written per state.** Where an `## Implementation Decisions` paragraph names
a container around ledger elements — a page shell, a panel, a section card, a list wrapper, the page
surface — it names the breakpoint or state it applies to, says what every other state gets (including
"no panel" where a state draws none), and cites the ledger row it comes from by that row's **Element**
and **States** cells. A container paragraph with no state on it reads as page-wide, and the
implementer builds it at every breakpoint.

**An Instruction cell keeps the grill's addition marker verbatim.** Where the grill's
`## Fidelity decisions` marked a decision as adding a visual property the ledger does not hold for
that row — `added — not in the design: <property>` — the Instruction cell carries that string
character for character, in the grill's own words. A shadow, a border, a background, a radius or a
hover surface that reaches an Instruction without the marker is an unmarked addition, and an unmarked
addition is a defect.

## Process

### 1. Identify the lead work item

From the grill context, identify the work item (or items) discussed. The **first** one
introduced in the grill is the **lead**; any others are **followers**.

The lead is a requirement-level item — whatever this board's process calls that. Do **not**
assert a type name; process templates disagree about it. Verify instead that the lead's title
carries **none** of the adapter's title prefixes: a `[SPEC]`, `[TASK]`, `[FINDINGS]` or `[BUG]`
is never a lead.

### 2. Resolve mode

Run in parallel with the MCP probe above:

- **Fetch lead:** `mcp__ado__wit_work_item` (`action: "get"`) with `expand: relations` and **no** `fields`
  filter — the two are mutually exclusive, and a `fields` filter silently suppresses the
  relations this step reads (see `_shared/ado-workitem-authoring.md` §4).
- **Mode:** look at the lead's `Hierarchy-Forward` (Child) relations and fetch each child's
  title. Any title starting with `[SPEC]` → **UPDATE** that one. None → **CREATE**.

### 3. Explore the codebase (light touch)

If the grill already walked the relevant code, skip this. Otherwise, briefly explore the files
and modules touched by the decisions to confirm names and locations. Look for deep modules:
encapsulated functionality behind a simple, testable interface that rarely changes.

### 4. Synthesize the SPEC body

Use the template below. **Omit any section that has no content** (e.g., no migration risk →
drop the section entirely, don't write "None"). Exception: `## Scope` is always present.

Apply the authoring invariants in [`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md)
to the body **before sending** — angle-bracket escaping (§1) and PR-reference linking (§2) both
have to be right at synthesis time to survive later edits.

**How the `## Fidelity ledger` table is emitted.** Write it as literal HTML `<table>` markup, never
as a markdown pipe table. A `[SPEC]` description is an HTML field in every case that matters:
`action: "update"` carries no `format` flag and falls back to HTML (§1), so the first UPDATE pass
turns a pipe table into a run of plain text and the eleven columns are gone with no error anywhere.
`<table>` markup survives both a `format: "Markdown"` create and every HTML fallback after it.

- One `<tr>` of `<th>` cells for the header — one `<th>` per column, all eleven: the brief's nine
  (Element, States, Exact copy, Tokens, Layout facts, Interaction, Source, DS candidate, Fidelity
  class) plus Decision and Instruction. Count them before sending; a table with ten is a dropped
  column, which is the failure `../_shared/fidelity-ledger.md` §1 forbids.
- One `<tr>` of `<td>` cells per ledger row, in the brief's order, each cell holding that cell's
  text character for character.
- Escape `<` and `>` **inside** cell text as `&lt;` / `&gt;` per §1, and a literal `|` needs no
  escaping once the table is HTML. Wrap a token in `<code>` where the brief had backticks.
- The pin line is a single `<p>` element directly above the `<table>`, its text copied character for
  character from the brief, with `<code>` in place of the brief's backticks and the `·` separators
  left as they are.

**How the `## Readiness` section is emitted.** Write each sub-list as literal HTML `<ul>`/`<li>`
markup, one `<li>` per item, never as markdown bullets, and put the class name in an `<h3>` above
its list. `action: "update"` falls back to HTML (§1), so the first UPDATE pass turns a markdown
list into one run of plain text with no error anywhere. The `<ul>` markup survives both a
`format: "Markdown"` create and every HTML fallback after it. Escape `<` and `>` inside item text
per §1.

**How the `## Design reference` section is built.** Only when the grill used design screenshots and
no design brief:

- **Save each image the grill relied on** to
  `<repo-root>/.claude/briefs/<ticket>/screenshots/<image-id>.<ext>`, the folder `figma-to-brief`
  uses. `<ticket>` is the lead work item's id, its ticket key per
  [`_shared/ticket-source.md`](../_shared/ticket-source.md) §3. `<image-id>` is a slug of what the
  image shows, such as `order-list-empty`, and `<ext>` is the file's own extension. Copy the file
  the grill read, or download it while its url still answers. An image with no file left to copy,
  such as one pasted into the chat or behind an expired url, is exported again from its design node
  when a design tool that writes a file is reachable. Otherwise its row still names the path it
  should be at, and the final print carries one deviation line naming the image and that path.
- **The folder must be git-ignored**, because `work-on-spec` discards untracked files with
  `git clean -fd`, and that deletes every untracked file git does not ignore. Before the first
  copy, run `git check-ignore -q .claude/briefs/<ticket>/screenshots/<image-id>.<ext>`. When it
  fails, add the line `/.claude/briefs/` to the file `git rev-parse --git-path info/exclude`
  names, never to `.gitignore`, and run the check again. A check that still fails is a stop, before
  anything is published.
- **Nothing reaches the tracker**: no attachment, no image tag, no image url, as in the Figma
  variant of `../_shared/fidelity-ledger.md` §3. A human who wants to see a design opens its node
  link.

Emit it as HTML, for the reason the two rules above give: a `<table>` with one `<tr>` of three
`<th>` cells (Image, Design node, Use), then one `<tr>` per image. Image is the repo-relative path
in `<code>`; Design node is the node link, or `no link`; Use says which part of which screen, in
which state, the image is the target for. Under the table, an `<h3>Overrides</h3>` and a `<ul>`
with one `<li>` per grill decision that overrides the images, each naming the path of every image
it overrides.

<!-- String contract: this template is the only writer of the `Base branch:` line. `work-on-spec`
Setup step 2 parses it and `to-spec-tasks` step 3 reads it. Reword it, move it off the body's
first line or decorate it, and change both readers in the same commit. -->

<spec-template>

Base branch: <branch>

Only when the grill settled that this work stacks on another branch, so it starts from that branch
and its pull request targets it. Write the branch name bare: no backticks, no link. Omit the line
for ordinary work. It is the first line of the body, outside every section, so a section merge
never touches it.

## Scope

Implements decisions for:
- #<id> — <title>
- (when grouped) #<id> — <title>

## Implementation Decisions

The technical decisions locked during the grill:
- Modules built/modified and their interface shapes
- Architectural choices
- Schema or API contract decisions
- Library / pattern choices
- Technical clarifications agreed in the grill
- Container decisions — each stated per breakpoint/state, citing its ledger row

## Modules

Major modules touched, with rationale for any deep-module extraction.

## Critical files & areas

Concrete pointers the next session must read or be aware of before starting. File paths and
short rationale — enough context so the next session doesn't waste tokens rediscovering.

- `path/to/file.ts` — why it matters
- `path/to/dir/` — pattern to follow

## Fidelity ledger

Only for specs whose design source was a **design brief** with a `## Fidelity ledger`. The brief's
rows for everything this spec covers, pasted verbatim with every column, plus the Decision column —
built per `../_shared/fidelity-ledger.md` §1. This table is the facts, and nothing else in the body
substitutes for it. A spec with this section has no `## Design reference`, so this section is the
only design surface the spec has: it holds the rows and the pin line both.

Emitted as HTML `<table>` markup with eleven `<th>` cells, per the emission rule above.

One line above the table pins what the rows are true at:

Pinned at figma `<fileKey>` · node `<nodeId>` · version `<versionId or YYYY-MM-DD>` · brief `<path>`.

Omit the section for specs with no brief.

## Design reference

Only for specs whose grill used design screenshots and no design brief. A spec with a
`## Fidelity ledger` has no `## Design reference`: the brief wins. One row per image, then the
overrides, built and emitted per *How the `## Design reference` section is built* above.

Omit the section for specs with no screenshots.

## Readiness

Only when a `## Readiness` block from `/lk:readiness` is in the conversation. Carry the block
through as printed: one sub-list per class (missing context, credential or access, external
dependency, ambiguous acceptance criterion), each item with its recorded answer (`given`,
`external step`, `deferred` or `open`). Do not rewrite, reorder or complete it. Omit the section
entirely when no block is in the conversation; never write a stub or a "None" placeholder. No
skill reads it back mechanically; `to-spec-tasks` reads it as prose.

Emitted as HTML `<ul>`/`<li>` markup per the emission rule above.

## Migration risk

For each table / RPC / column requiring expand/contract:
- The artifact affected
- Whether legacy is removed afterward (drives 3-part vs 2-part split)

## Testing Decisions

What makes a good test for this work, which modules get tests, references to prior art in the
codebase.

## Out of Scope

Engineering-side deferrals only. Do NOT restate product scope — that lives on the parent work
item.

## Open Questions

Things the grill flagged but didn't resolve. Non-blocking — for follow-up in `to-spec-tasks` or
implementation.

---
Generated by to-spec on <YYYY-MM-DD>.

</spec-template>

The spec carries **no splitting advice**. A `[SPEC]` always produces at least one `[TASK]`, so
there is nothing left to advise on; `to-spec-tasks` decides where the cuts fall, against
current code state rather than against a guess made at synthesis time.

### 5. Publish

**UPDATE mode:** apply the merged body with `mcp__ado__wit_work_item_write` (`action: "update"`) (`op: replace`,
`path: /fields/System.Description`), then skip to step 7 — parent, assignment, and follower
links already exist.

**CREATE mode:** call `mcp__ado__wit_work_item_write` (`action: "create"`):

- `project`: the adapter's **work-item project**
- `workItemType`: the adapter's **work-item type**
- `title`: the `[SPEC]` prefix followed by the lead's title
- `description`: the synthesized markdown body
- `System.IterationPath`: inherit from the lead work item

Then, per [`_shared/ado-workitem-authoring.md`](../_shared/ado-workitem-authoring.md):

- Link the new `[SPEC]` as a **child of the lead** (§3) — a separate `wit_work_item_link_write` (`action: "link"`)
  call, never `System.Parent` at creation.
- Verify the child link landed before reporting (§5).
- Assign to the current user (§6).

### 6. Link followers (group case only)

For each follower, add a `Related` link to the `[SPEC]` via `mcp__ado__wit_work_item_link_write` (`action: "link"`).
This makes the spec discoverable from any work item in the group via the "Related Work"
sidebar. Skip in UPDATE mode unless the grill introduced a new follower.

### 7. Report

Filter: `../_shared/final-prints.md`. The `[SPEC]` is one click away and carries its own scope, its own sections and its own Related Work sidebar, so print the link and the next command and stop.

```
[SPEC] #<id> created: <url>          — or "updated: <url>" in UPDATE mode
/ado-workflow:to-spec-tasks <id>
```

**No scope line, no list of sections merged, no roll-call of the followers linked** — the sidebar shows every one of them, and §5 already verified each link as it landed.

Above the command line, a line per **deviation**: something merged, dropped or reshaped in a way the human would not predict from the conversation they just had — an UPDATE that superseded existing content, a ledger that replaced a `## Design reference`, a design image with no file at its path, a section left deliberately empty, a follower that could **not** be linked. That last one is an escalation and prints even when nothing else does; the protected class in the shared filter is never a conciseness cut.

## Stops here

Do not modify the lead work item's description. Do not change any state. Do not break the spec
into `[TASK]`s — that is `to-spec-tasks`. Do not enter plan mode.
