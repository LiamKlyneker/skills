---
name: setup
description: Set up the current project for the lk plugin — write or gap-fill `.claude/project/adapter.md` for the `tackle` and `grill` bundles, then run doctor. Run it after installing or updating the plugin. It does not install plugins. Invoke /lk:setup to set up, or /lk:setup doctor to check an existing setup.
disable-model-invocation: true
---

# Setup

Read `../install/setup.md` and follow it. It is the one installer every plugin in this
marketplace shares; this file only names the bundles this plugin ships.

| Bundle | Covers |
|---|---|
| `tackle` | `tackle`; GitHub projects only |
| `grill` | `grill` and `deep-grill` |

The other `lk` skills need no setup.

## Picking the bundle

- **No argument** → Ask which of the bundles above to set up — one, or both. Offer both as the
  default, or `grill` alone when the project's tracker is not GitHub.
- **An argument naming a bundle above, or describing one** ("the QA part") → that bundle.
- **`doctor`** → doctor mode, with `--bundle` for each bundle above that the adapter already
  carries sections for. With no adapter at all, pass `--bundle` for every bundle above, so the
  missing adapter reports as a problem rather than a clean run.
- **A bundle this plugin does not ship** → name the plugin that ships it, from
  `../install/bundles.md`, and stop.

Two bundles run as two passes of `setup <bundle>` against the same adapter, in the table's order:
`tackle` settles the tracker, which `grill` leaves open. Run doctor once per bundle at the end, not
after each pass.
