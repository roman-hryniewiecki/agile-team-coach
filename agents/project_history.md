# Project history

A running record of the structural changes to this repository: what changed, and why, so that
the reasoning survives when the diffs no longer explain themselves. The model's own content is
not tracked here — `Project definition.md` holds that, and `meta-model/Methodology.md` the
method. This file is about the machinery around them.

Keep it free of any organisation's name. It lives on the branch that is shared publicly.

## Where things stand

- The model is data in `meta-model/data`, with the documents' prose in `meta-model/text`. One
  script, `meta-model/build/build.py`, generates everything else.
- Every build writes to `dist/<name>/<version>`. `dist/generic` is the model with nothing laid
  over it; a profile writes beside it. Nothing under `dist` is hand-written, nothing outside it
  is written by the build.
- A profile in `profiles/<name>` adjusts the generic model for one organisation.
- The repository lives in two places: a public one holding the generic model, and a private one
  that adds profiles and publishes to GitLab Pages.

## 4 December 2026 — the starting point

Version 0.8 of the model, generated documents committed at the top of the repository and in
`meta-model/views`. One host. No profiles.

## 7 December 2026 — profiles, versions, publishing

### Two hosts, one history

The repository gained a second home: a public one for the generic model, a private one for a
tailored copy. `upstream` is the public remote, `origin` the private one, and `main` tracks
`origin` so the day-to-day push stays private and publishing is deliberate.

Git cannot filter content per remote — a branch either carries a commit or it does not — so the
separation rests on a rule rather than on configuration: **everything specific to an
organisation lives inside its profile and its output, and nowhere else.** The rule was chosen
because it is checkable in one `git grep`, not because it is tidy.

### Profiles (`05ca55d`)

A profile adjusts the model for one organisation. Decisions taken, with the reasoning:

| Decision | Why |
|---|---|
| Overlay **row by row**, not file by file | A profile that copied whole files would look small in the diff while silently freezing hundreds of generic rows at the version they were copied at. Later corrections would never reach it. |
| A profile **adjusts rows that exist**; it cannot add or remove | The shape of the model stays identical everywhere, so every check in the build still means something when it runs against a tailored model — and it does run against the merged model. |
| Profile directories carry the **organisation's real name** | Considered a codename; rejected as an indirection to maintain. |
| Output is the **full set**, not just the circulated documents | Reviewing a tailoring needs the model document and the balance check, not only its output. |
| The **generic documents stay** in a tailored checkout | Deleting them would create a delete-vs-modify conflict on every sync — the one recurring conflict the design exists to avoid. |

Prose is the exception: a file in a profile's `text/` replaces its generic counterpart whole,
because sentences cannot be merged row by row.

The build reports every value a profile changed, and every profile row that has *stopped*
changing anything — the signal that the generic model has caught up and the row can go.

### Versions (`05ca55d`)

A build is `MAJOR.MINOR`. The major is the generic model's version, renumbered from 0.8 to a
whole number 1 so the pair reads as one number for the model and one for the adjustment. The
minor is how far a profile has moved since that generic version; the generic build is always
`MAJOR.0`.

A profile declares which generic version it was reconciled against. When the model moves past
it the build stops and asks for a review, then a reset to `.0`. The reset is the point: `2.3`
means three rounds of tailoring since generic 2, which is a question people actually ask.

### `dist/` (`0991b99`)

All generated files moved out of the repository root and `meta-model/views` into
`dist/generic/1.0`. The line between written and generated became a directory rather than a
convention. Versions accumulate side by side; a published document stays at the address it was
found at, which matters when it is a role definition someone may have been graded against.

### Publishing (`b51d462`, `1bac00d`)

A job copies the committed `dist` to GitLab Pages, serving `dist/<name>/<version>` at
`/<name>-<version>`. It copies rather than rebuilds, so what is served is what was reviewed, and
the pipeline needs neither the Python dependencies nor a browser.

Pages has **one access setting for the whole site**, so it has to match the most restricted
profile on it. Worth settling before the first tailored profile is merged.

### Self-contained documents (`f7264d6`, `b09e69f`)

Links to anything the build produced are relative, so a build works served from anywhere or
opened off a disk. Only links to repository files are absolute, through `repo_url`.

**A profile must set its own `repo_url`.** Left at the generic value, every link in a tailored
document would point at the public repository, at paths that exist only privately, with the
profile's name in each of those public URLs. The build refuses.

PDFs are the exception, found the hard way: a browser printing a relative link writes it into
the PDF as a file path on the build machine. The printed form routes every link through
`repo_url` and is rendered from a separate page outside `dist`.

### Reading layout (`f7264d6`, `d4a69fd`, `4299cb4`)

The three documents meant for reading sit at the top of each build, the one-page comparison as
`index.html` so a bare address opens something. Each carries the same bar: one-page comparison,
role definition, positioning overview.

The prose documents were set to the width of the A4 text column, right on paper and wrong on a
wide screen. On screen they now put the sections down the left in a list that follows the
reader, hold prose to a readable measure, and give tables the rest of the width.

All three share one frame, 1280px, so the bar does not move as a reader changes tab. The width
is absolute on purpose: an attempt with `rem` failed silently because the two kinds of page set
different root font sizes, so the same `94rem` resolved to 1052px on one and 1203px on the
other.

Every screen rule sits inside `@media screen`; the printed page was already right.

### The publishing files are not shared (`51070f9`, `6b7d215`)

The pipeline configuration and its script do nothing in the public repository and name a runner
belonging to one organisation, so they are untracked there. But a pipeline only runs from a
committed configuration, so untracking them everywhere would mean nothing ever publishes. The
private copy therefore keeps a branch of its own: the shared branch plus one commit holding the
two files, pushed only privately. The job runs on that branch by name, so publishing does not
depend on a project setting.

## 8 December 2026 — decided, not yet built

Four decisions taken before the next piece of work, which adds two layers of local tailoring
on top of a redistributed generic model. Recorded here because the reasoning is the part that
will not be obvious from the diffs.

| Decision | Chosen | Why |
|---|---|---|
| How layers relate | **Chained profiles.** A profile declares what it extends; any depth | Each layer is publishable in its own right, so a company-wide job architecture is a product other parts of the organisation can sit on, rather than something duplicated into every local profile |
| What a layer may do | **Adjust generic values, and add tables and views of its own** | A job architecture is not a tailoring of the model; it is a separate structure mapped onto it. Keeping the generic tables adjust-only means every existing check still means what it meant |
| Version numbers | **One component per layer**, `2.3.1` | The number carries the whole provenance, and the staleness guard that already exists for one link applies to each link in the chain |
| Changelog | **Narrative plus a generated list of changes** | A release needs someone to say what it means; the mechanical half cannot drift from the data, so the two together are both readable and true |

Two consequences worth stating, because they are easy to miss:

- **Order matters.** The generic redistribution has to land before the layers are built. A generic
  bump invalidates every layer beneath it by design, so building layers first would invalidate
  them immediately.
- **A layer's tables need a generic way into the prose.** The marker that renders one is written
  so that `build.py` never learns an organisation's vocabulary: the mechanism is shared, the
  table and the words around it belong to the layer.

## Rules that have to keep holding

1. Nothing specific to an organisation outside `profiles/<name>/` and `dist/<name>/` — including
   in commit messages, which no file-based check will catch.
2. A profile sets its own `repo_url`.
3. Generated output is never hand-edited; the fix belongs in the data, the text, or a profile.
4. PDFs rebuilt on a machine without the document font re-flow every line. Whoever holds the
   canonical build makes them; everyone else discards that churn rather than committing it.

## Open

- Pages access control, before the first tailored profile is merged.
- No profile exists yet; the overlay has been exercised only against throwaway ones.
- The `.md` documents link out of the build and so do not resolve when served from Pages. They
  are for reading in the repository; the HTML is what Pages serves.
