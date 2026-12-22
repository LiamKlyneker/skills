# Setup

The procedure every plugin's `setup` skill follows. That skill names the bundles its plugin
ships and sends you here; this file is the one engine behind all of them. Every path in this
file is relative to the directory that holds it — `install/` in the canonical repo, and
`skills/install/` in a plugin, where a packaging symlink dereferences into the install cache.

Two modes, and only two — the two jobs no distribution mechanism can do for you:

- **`setup <bundle>`** — bootstrap `<repo-root>/.claude/project/`: the adapter, the
  interview that fills it, and any gate the bundle offers.
- **`doctor`** — say when an install has rotted, in the failure classes that fail silently.

## What setup does not do

**It does not place skills.** The platform does that, and does it better — installation,
versioning and updates are all things it has and a pile of symlinks never did:

- **Install** → `/plugin marketplace add LiamKlyneker/skills`, then `/plugin install
  <plugin>` from a session running under the config directory you want it in. Plugins are
  stored per config directory, so personal / client / other is an independent decision each
  time. **This is the only way a published skill reaches a machine.**
- **Make it travel with a repo** (collaborators, CI, cloud agents) → committed project
  settings naming `plugin@marketplace`, never a path only one laptop has.
- **Author against a working tree** → `claude --plugin-dir <path-to-plugin>`, session-scoped
  and branch-agnostic. That is a dev mode, not a way to deliver anything (ADR 0010).

So there is no `update` mode here, no copy-in mode, no symlink mode, and nothing writes
outside `.claude/project/`. If you are asked to put skills somewhere, name the route above
and stop — do not hand-roll it.

The layout being bootstrapped is settled elsewhere and is not up for negotiation here: a
project owns exactly one directory (`<repo-root>/.claude/project/`), and **a project never
owns a `_shared/`**. See `README.md`.

Bundles are defined in `bundles.md`. **Read that file — never hardcode a
section list.** A bundle names *adapter sections*, not skills; see that file for why the
two are separate namespaces from the plugins.

## Resolving canonical

Both modes need the path to the canonical skills repo on this machine — the adapter
template, the gate templates and `doctor.sh` all live there.

- If this file was loaded from the canonical repo — a `--plugin-dir` session, or a
  checkout you are sitting in — its own physical location *is* canonical:
  `cd "$(dirname <this setup.md>)/.." && pwd -P`.
- If it was loaded from an install cache, that copy carries the templates and `doctor.sh`
  too (they are dereferenced into it), so the same resolution works and needs no clone.
- Otherwise ask. Never guess a clone path.

If the target project *is* the canonical repo, stop: it bootstraps nothing into itself.

---

## `setup <bundle>`

### 1. Resolve the ground truth

Repo root (`git rev-parse --show-toplevel`) and default branch. If the target is not a git
repo, stop and say so — every workflow bundle assumes one.

`gh repo view --json nameWithOwner,defaultBranchRef` answers both **on a GitHub-tracked
project**. An Azure DevOps one has no `gh` remote and never will: take the default branch
from git, and everything else from the interview. Which case you are in is the bundle's
call, settled in step 3a — not a guess from whether `gh` happened to succeed.

### 2. Read the bundle

Look it up in `bundles.md`. **Status `pending #N` → refuse**, name the issue,
and stop. Do not partially bootstrap, and do not substitute a neighbouring bundle.

### 3. The adapter

If the bundle's **Adapter sections** field is empty, the bundle is adapter-free — create
no `.claude/project/`, run no interview, skip to step 5.

Otherwise copy `adapter.template.md` → `<repo-root>/.claude/project/adapter.md`
**only if absent**. A filled adapter is the project's own work and is never overwritten,
never re-templated, never reordered. If one already exists, read it and treat the
interview as a gap-fill for the bundle's required sections only.

#### 3a. Settle the tracker

The template is **tracker-parametric**: `## Repo` and `## One-time repo preconditions` each
ship a `### GitHub` and an `### Azure DevOps` sub-section, and a filled adapter keeps
exactly one of the two — two sub-sections means every skill gets two answers to the same
question. Which one is not a question worth asking, because the bundle already decided it:
read the *Which tracker a bundle implies* table in `bundles.md`, the same way
you read **Adapter sections**. Never hardcode the mapping here.

**A fresh copy — the file did not exist and you created it this run:**

1. Write the `Tracker:` line in `## Repo` to the bundle's tracker.
2. **Delete the non-chosen tracker's `###` sub-section**, from both `## Repo` and `## One-time
   repo preconditions`, along with the template's own instructions to make the choice: the
   *Pick your tracker first* note near the top, and the "delete the other" sentence under
   each of those two sections. The choice is made; instructions to make it are exactly what
   keeps a filled adapter still reading like a template.
3. Everything between those two sections is tracker-agnostic. It is not forked, not
   duplicated, and not touched here.

**A bundle the table says implies neither tracker settles nothing here.** Write **no**
`Tracker:` line, delete **neither** sub-section, and leave the *Pick your tracker first* note
where it is. An adapter-free bundle never reaches this step at all; one that needs a section
but no tracker — `grill` — does, and picking a tracker for it would invent a fact no skill in
it reads. When a tracker-bound bundle is installed against that adapter later, it finds no
`Tracker:` line and **both** sub-sections present: that combination is the "carries both, or
neither" gap-fill case below, not the absent-means-`github` fallback and not a contradiction
to stop on.

**A bundle the table says implies *either* tracker asks, then settles it exactly like a
tracker-bound one.** `figma-tools` is the case: it files on both trackers, so the table cannot
answer for it, but its filing rows sit inside the `## Repo` sub-sections and an adapter keeping
both would offer one page spec two filing targets. So on a fresh copy, ask the human which
tracker this project runs — one question, and the only tracker question setup ever asks —
then take the three steps above unchanged: write the line, delete the other sub-section, touch
nothing in between. `qa` is settled the same way, since `prove-branch` reads one tracker's
sub-section of `## Repo` to find the run's ticket and pull request. "Either" is a question to
ask, never a licence to guess, and never the same as "neither".

**An adapter that already exists — delete nothing.** Read its `Tracker:` line; **absent
means `github`**, which is what every adapter written before that line existed is. Then:

- Tracker matches the bundle → gap-fill the bundle's missing sections and nothing else.
- Tracker contradicts the bundle → **stop and hand it back.** One project runs one tracker,
  and reconciling that is a human decision, not a rewrite.
- The bundle implies *either* → there is nothing to contradict. Whatever the line says is a
  tracker it files on: gap-fill, and do not ask the tracker question.
- It carries both sub-sections, or neither → that is a gap-fill question to ask, never a
  licence to delete.

#### The never-delete boundary, stated because it looks like a contradiction

Step 3's never-overwrite rule and step 3a's deletion are about two different files, and the
deletion is the strictly narrower one. Never-delete governs **an existing adapter** — the
project's own work, filled in by a human. That file is never overwritten, never
re-templated, never reordered and never pruned, including sections the bundle does not
require. What 3a removes is a section of a **fresh template copy this run made seconds
ago**, which nobody has ever filled in.

All three conditions must hold or you delete nothing:

- the file did not exist when this run started, and you created it from the template;
- nothing has been written into it yet beyond the `Tracker:` line;
- what you remove is exactly the non-chosen tracker's `###` sub-sections plus the
  scaffolding naming that choice.

Miss any one of them and the rule is the plain one: **gap-fill only, delete nothing.** In
particular, an install run against a repo that already has a filled adapter deletes
nothing at all — not the other tracker's sub-section, not a stale row, nothing.

The deletion earns its narrow exception because the alternative is permanent noise: an
ADO-only repo that keeps the `### GitHub` sub-section keeps its `<owner>/<repo>`
placeholder forever, and `doctor` reports it `UNFILLED` on every run from then on. A check
that is always noisy is a check nobody reads.

**The second exception: a Pending section is a gap.** A section `setup` wrote in Pending mode
(step 4) holds a marker, not an answer, and a later run replaces it with real content once the
code exists. All three conditions must hold or you replace nothing:

- the section is `## Commands`, `## App facts` or `## Verify ladder`;
- its whole body, blank lines aside, is exactly the `Pending:` literal and nothing else;
- the repo now has what the inference table reads for that section, or the human has
  answered its questions.

Then gap-fill that section as if it were missing, and touch nothing else. **Any other content
in a section that carries the literal makes it the project's own work**: a line added under the
marker, an edited marker, a marker beside real rows. `setup` stops, shows the section, and asks
the human what to do with it. It never merges into it and never overwrites it.

This exception earns its place for the same reason as the first: nobody filled the marker in.
`setup` wrote it as a placeholder that a human can read, so replacing it destroys no one's work,
and keeping it would leave `doctor` warning `PENDING` on every run after the code exists.

### 4. Interview — infer first, ask for the rest

Read `interview.md`. The rule: anything a file already states, read; only
ask for what no file in the repo can answer. Asking for a test command that is sitting
in `package.json` is how an install earns a reputation for being tedious.

Fill only the sections the bundle requires. That list is what keeps the interview finite
and bundle-specific rather than asking every question every time.

**Pending mode: a code section may wait for the code.** When the *Read this* column of the
inference table in `interview.md` finds nothing for `## Commands`, `## App facts` **and**
`## Verify ladder` — no manifest, no scripts, no tests — ask one confirmation for the whole set,
not one per section:

> No manifest, scripts or tests yet — is the stack still undecided?

- **Yes** → write this literal, byte for byte, as the **whole body** of each of those three
  sections the bundle requires, with `<plugin>` replaced by the plugin whose `setup` is running
  (`prd-workflow`, `ado-workflow`, …):

  ```
  Pending: this repo has no code yet. Run /<plugin>:setup again after the first code lands.
  ```

  Delete the template's rows and comments in those sections; the literal is all they hold.
  The adapter is then in **Pending mode**, and `doctor` reports each such section `PENDING`.
- **No** → run the normal questions for those sections. A prose-only repo with no manifest
  still has a real answer, and it gets one.

The literal is a parse contract shared by the installer and every skill that reads the adapter.
It is hardcoded, never registered in the adapter, and never paraphrased. There is no repo-level
"no code" mode: the question is about these three sections and nothing else.

**Only those three sections may carry the marker.** Every other section takes a real answer
now, and on a repo with no code one exists: `## Project gates` defaults to None, and "nothing
yet" is a true answer for `## Repo discipline`. The *no test suite* rule for `## Verify ladder`
in `interview.md` is a different case and stays as it is: it records a permanent fact, and
Pending records a temporary one.

**A later run leaves Pending mode** by the second never-delete exception in step 3: a section
whose whole body is the literal is a gap, and gap-fill replaces it from the files that now exist.

**Ask one tracker's questions, never both.** The tracker settled in 3a decides which
branch of `## Repo` and `## One-time repo preconditions` the interview covers — GitHub's
`owner/repo` and label vocabulary, or Azure DevOps' org, two projects, team, repository,
work-item type and board states. The other branch is not asked, not inferred, and (on a
fresh copy) no longer in the file. The two `figma-tools` filing rows live in that same
branch, so they are asked in the surviving tracker's terms — repos on GitHub, projects on
Azure DevOps — and never in both.

**A section that exists but is missing a row this bundle needs is a gap, not a finished
section.** Adding `figma-tools` to a repo that already ran `prd-workflow` finds `## Repo`
filled and correct, and still has to add its two filing rows to it. Add the missing rows,
leave every existing line exactly as the project wrote it, and add nothing the bundle did not
ask for — that is gap-fill, not the re-templating step 3 forbids.

**A row whose absence is the answer is not a question to press on.** `## Design system`
carries one optional row — the usage-rules sources — and leaving it out is what makes a brief
cite nothing.
Its two design-source sub-sections are optional on the same terms: leaving `### Figma source`
out is what makes `figma-to-brief` stop when invoked, leaving `### Prototype source` out is what
makes `prototype-to-brief` stop when invoked, and nothing warns about either. `## Repo`'s
GitHub sub-section carries two more — `Branch pattern:` and `PR template:` — and leaving each
out is what keeps a run on `prd/<n>-<slug>` with the loop's own PR skeleton, which is what
every project got before those rows existed. The Azure DevOps sub-section carries
`PR template:` on the same terms; its `Branch pattern:` is not optional. `## Repo` itself carries
one more, `Ticket source:`, asked only for `figma-tools`: leaving it out is what makes the brief
skills read tickets from the `Tracker:` line. Its `Design surface:` row, asked only for `tackle`, is
optional on the same terms: leaving it out means `mockup`. Ask once, accept "no"
as a complete answer, delete the row, and record no warning anywhere. An install that ends with
an adapter carrying none of them is finished, not half-filled. `## Design system`'s
`UI component lab:` row is not asked at all: `/figma-tools:create-ui-component-lab` writes it,
so a fresh copy drops it and gap-fill never adds it.

**`## QA` is asked only when the bundle declares it, and it takes credential names, never
credential values.** Ask each of its ten rows once, in the template's order: the session method
(`api` with its sign-in endpoint, or `manual`); the credential environment variables, as a
variable **name** for the username and one for the password per role the flows need; the staging
URL of this app, an `http(s)` URL; the QA folder, which defaults to `.claude/project/qa/` beside the adapter and is taken
as the default unless the human names another; the preview URL pattern, in the template's `<pr-number>` notation or the literal
`pr-comment`; whether HTTP Basic Auth sits in front of the preview and, when it does, a variable
**name** for its username and one for its password — "no" is a complete answer, deletes the row and
records no warning; the time zone the app's users are in, as an IANA name — "no single one" is a
complete answer and deletes the row; the feature-flag override, or `none`; and the browser automation consent, which is
`yes` or the section is not written; and whether the QA skills may write to staging, as one yes or no — `yes` lets `qa:prove-branch` make the items its flows start from on staging itself, creating only items named `qa-setup` and only after its approval gate, and lets `qa:setup-env` make the first recipe's item the same way, and `no` has them make none. The permission is a project decision and is never granted in the middle of a run. **Never ask for a state, an org or an account id.** The `Sibling apps` row is
not one of the ten and is not asked at all: `qa:prove-branch`'s recipe learner writes it when a
recipe first needs an app and the developer confirms it, so a fresh copy drops it, gap-fill never adds it, and an
adapter without it is not a gap. Setup writes no file in the QA folder: the folder and its files
appear on first use, and an old *Known accounts* row in an existing adapter stays where it is,
since setup never deletes from the adapter. **Never ask for a username, a password or a token,
never write one into the adapter, and never echo one a human volunteers** — the adapter is committed,
and a value in it is a leaked secret. If a human offers a value, record only the name of the
variable it belongs in and tell them to export it in their own shell. `doctor` then checks that
every named variable is set and is a valid variable name, that the session method is `api` or `manual`, and that the *Staging URL* row is present and, once
filled, an `http(s)` URL; whether the method
yields a working session is the skill's check at run time, not the installer's.

### 5. Gates

Offer a gate only when the bundle declares one, or when the interview surfaced a real
silent-failure class. Copy the template to `.claude/project/<gate>.md`, then **register
it in the adapter's `## Project gates` table** — that registry is the only place a gate
is ever named, which is what keeps canonical skills generic instead of forked to hardcode
one project's filename.

An adapter-free bundle whose gate is accepted needs an adapter after all, since the
registry lives in it: create one from the template with `## Project gates` filled and
leave the rest for whenever a bundle asks for it. Offering the gate is one yes/no question
— it is not the interview, and it does not turn into one.

### 6. Commit boundary

`.claude/project/` is **committed**, always. It is the project's own facts, it is the only
thing setup writes, and it is the one part of the wiring that has no distribution
mechanism and never will.

How the skills themselves reach this repo is a separate decision and a platform-level one
— see [What setup does not do](#what-setup-does-not-do). Say which route applies
here so it is a decision rather than an omission. Do not commit anything yourself unless
asked.

### 7. Run `doctor` and report

Always. A bootstrap that does not end in a clean doctor run is not finished.

---

## `doctor`

```bash
<this-dir>/doctor.sh [--repo <path>] [--bundle <slug>] [--quiet]
```

`<this-dir>` is wherever this `setup.md` was loaded from — `skills/install/` inside a plugin's
install cache copy, or `install/` in the canonical repo. The script sits beside this file in
both, and infers everything else it needs from its own location, so never reconstruct the
path from a repo root.

Deterministic on purpose — every check here is mechanical, and a check that is
paraphrased differently on each run is not a check. Run the script; do not re-implement
its checks by hand or "spot-check" a subset.

| Label | Means |
|---|---|
| `BANNED` | a project-owned `_shared/` — shadows canonical for any copied skill |
| `DANGLING` | a symlink under `.claude/` whose target is gone |
| `HOLE` | a skill reaching this repo reads the adapter, and there isn't one — from `.claude/skills/`, or from a plugin the repo's committed `.claude/settings.json` enables |
| `UNFILLED` | the adapter still carries the TEMPLATE marker or template placeholders, or is missing a `##` section the named bundle needs, or its `Branch pattern:` uses a placeholder nothing substitutes |
| `POINTER` | the adapter points at a file that isn't there — a gate registered in `## Project gates` with no sibling file next to `adapter.md`, or a `## Repo` → `PR template:` path that is not a file in the repo |
| `SHARED` | a skill reads `../_shared/x.md` that does not resolve from where it sits |
| `BUNDLE` | `--bundle` named a slug `install/bundles.md` does not define, or one whose **Status** is not `ready` |
| `MISSING` | a bundle offers a gate template that canonical does not ship |
| `QA-ENV` | the adapter's `## QA` names a credential environment variable that is not set in the shell doctor runs in |
| `QA-SESSION` | the adapter's `## QA` has no *Session method* row, or one whose value is not `api` or `manual` |
| `QA-BASIC-AUTH` | the adapter's `## QA` has a *Preview basic auth* row that does not name exactly two variables, names one that is not a valid variable name, or names one that is not set in the shell doctor runs in |
| `QA-STAGING-WRITES` | the adapter's `## QA` has a *Staging writes* row whose value is not `yes` or `no`; an absent row is not reported, since `qa:prove-branch` reads it as `no` |
| `QA-STAGING-URL` | the adapter's `## QA` has no *Staging URL* row, or one whose filled value is not an `http(s)` URL |
| `PENDING` | **a warning, not a problem**: `## Commands`, `## App facts` or `## Verify ladder` holds the `Pending:` literal, so the adapter is in Pending mode until the first code lands and `setup` runs again. Never reported as `UNFILLED` |

`WARN` lines (a loose file in the skills directory, a manifest doctor could not read, a PR
template recorded as a content snapshot rather than a path) and `PENDING` lines count as
warnings, not problems. `OK` and `INFO` are neither, and `--quiet` hides them.

Exit 0 clean · 1 problems · 2 usage error.

**Where skills come from is a lookup, not a check.** A published skill reaches a session
exactly one way — an installed plugin — so doctor reads the plugin caches and the plugins a
repo enables in its committed settings, and reports what it finds as `INFO`. It never reports
a plugin-provided skill as missing, and **a repo with no `.claude/skills/` at all is the
normal shape**, not a broken one.

**What lives in a project's own `.claude/skills/` is the project's business.** Doctor names
each entry and moves on. It does not compare them against canonical, against a plugin's
inventory, or against each other — there is no second delivery route for a published skill to
arrive by, so a directory there is a skill the project owns rather than a competing copy of
one this repo ships (ADR 0010). What stays loud is what is *broken* rather than merely
different: a link whose target is gone, and a `_shared/` no project may own.

Nothing here scans a config directory's `skills/` folder. That check existed when two
delivery routes could load the same skill twice; with one route there is no second copy, and
auditing a machine's leftovers is not this repo's job (ADR 0007).

---

## Edge cases

- **Asked to install the skills themselves** → not setup's job. Name the
  marketplace route and stop. There is no other one.
- **Adapter exists but predates the bundle** → gap-fill the missing sections; leave
  everything else alone, including sections the bundle doesn't require.
- **Adapter-free bundle** → no `.claude/project/`, no interview, no questions. The gate
  offer is the only thing left, and it is optional.
- **A project's `.claude/skills/` holds something that looks like a copy of a published
  skill** → doctor no longer reports it, and neither do you as part of a bootstrap. If it
  comes up anyway, show the diff and hand it back: someone edited that copy for a reason,
  and replacing it silently destroys whatever was in it.
- **No `gh` remote** → the *GitHub* workflow bundles are unusable without one. Say so
  rather than filling `## Repo` with a guess. On `ado-workflow` it is expected, not a
  finding: that project's tracker facts come from the interview.
- **Existing adapter, other tracker** → stop. Never rewrite the `Tracker:` line and never
  delete a sub-section from a filled adapter; see step 3a.
- **Bundle implies *either* tracker** (`figma-tools`, `qa`) → ask on a fresh copy, then proceed as
  a tracker-bound bundle. Against an existing adapter there is nothing to ask and nothing to
  contradict; see step 3a.
- **The project is the canonical repo** → refuse.
- **Target has no `.claude/` at all** → normal; that is a fresh bootstrap.
