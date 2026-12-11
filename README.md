# Working with this repository

This repository holds the **Agile Team Coach** role: the research behind it, a meta-model of the four roles on the ladder, and the role documents generated from that model.

[`Project definition.md`](<Project definition.md>) says what the project is, what each folder holds and where the work stands. [`meta-model/Methodology.md`](meta-model/Methodology.md) says how the model is built. This file says how to work on it.

## 1. The model is the source

The model is data. It is held once, as CSV files in `meta-model/data`, with the prose of the role documents in `meta-model/text`. Everything else a reader sees is generated from those two folders by one script, so no view can drift away from the model.

| Edit by hand | Generated — never edit |
|---|---|
| `meta-model/data/*.csv` — the model | `dist/` — all of it, every build |
| `meta-model/text/*.md` — the prose of the documents | |
| `meta-model/build/build.py` — the generator | |
| `profiles/*/` — what one organisation adjusts | |
| `tools/` — the containment check, its git hooks, and the model comparison | |
| `index/`, `reports/`, `research_notes/` — the research | |

The line is physical: **nothing under `dist/` is written by hand, and nothing outside it is written by the build.** A hand edit to a generated file is lost on the next build without warning. If a document reads wrong, the fix belongs in `meta-model/data`, `meta-model/text`, or a profile.

## 2. Running the build

```bash
python meta-model/build/build.py                     # the generic model, into dist/generic/<version>
python meta-model/build/build.py --profile acme      # with profiles/acme laid over it, into dist/acme/<version>
python meta-model/build/build.py --no-pdf            # skip the PDF export (much faster)
```

On Linux and macOS the command is usually `python3`. The build needs Python 3 with `networkx` and `openpyxl`. For the PDFs it needs Edge or Chrome on Windows, or Chromium or Chrome on Linux; it looks for them in their usual install locations. On a machine with no such browser, run the build with `--no-pdf`.

The pages are set in Segoe UI where that font is installed and in the system's own sans-serif elsewhere, so the same build can break lines differently on two machines. The build prints a warning when a view made for one page runs onto a second. The script validates the data first. It lists every problem it finds and stops before it writes anything, so a failed build means the model is inconsistent, not that the generator broke. Its last step is the containment check described in section 3.

The normal change is a loop: edit the data or the text, run the build, read the result, commit the inputs and the regenerated outputs together in one commit. Committing a data change without its rebuilt documents leaves the repository self-contradictory.

## 3. Tailoring the model for one organisation

The model in this repository is generic: it describes the four roles as the industry defines them. Using it inside a real organisation means adjusting it — different levels, different electives, different wording.

That tailoring is kept in a **profile**, and a profile is self-contained:

```
meta-model/data/                       the generic model
meta-model/text/                       the generic prose

profiles/<organisation>/profile.csv    who it is for, and which versions
profiles/<organisation>/data/          the rows that differ from the generic model
profiles/<organisation>/text/          prose this organisation rewrites

dist/generic/<version>/                the generic model built, nothing laid over it
dist/<organisation>/<version>/         the same documents, built with that profile
```

Every build writes into `dist/<name>/<version>`, and `dist/generic` is simply the build with no profile. The two therefore have the same shape, file for file, so a tailored document can be read beside the generic one it came from, and `diff -r` between the two directories shows exactly what the tailoring did to the output. `dist/generic` is also the worked example: it is what a profile is departing from.

The build reads `meta-model/data`, lays the profile over it, and writes the result to `dist/<organisation>/<version>/`, leaving the generic model and `dist/generic` untouched.

The overlay works **row by row, not file by file**. A profile's CSV holds only the rows that differ, matched to the generic rows on their ID column; every row it does not mention stays as the generic model has it. So `profiles/<organisation>/data/skill_levels.csv` holding four rows means exactly four local decisions, and the build reports them. A profile that copied whole files instead would look small in the diff while silently freezing a few hundred generic rows at the version they were copied at, and later corrections to the model would never reach it.

This is what makes a profile readable as what it is: a short list of the places where one organisation departs from the generic model, and the reason the departure can be reviewed.

A profile **adjusts values in rows that already exist**. It cannot add a row or remove one, so it cannot invent a capability area, a service or a fifth role, and it cannot drop one. The build refuses a profile row whose key matches nothing generic, and refuses a column the generic file does not have. The shape of the model is therefore the same everywhere, which is what lets every check in the build — the roll-up rule, the monotonic levels, the system-map coverage — run against a tailored model and still mean something. All of those checks run on the merged model, so a tailoring that breaks the model fails the build.

Prose is the exception: a file in `profiles/<organisation>/text/` replaces its generic counterpart whole, because sentences cannot be merged row by row.

Each build prints what the profile did — every value it changed, from what to what — and, usefully, every profile row that has *stopped* changing anything. A row in that second list means the generic model has caught up with a local decision, and the row can be deleted.

### Version numbers

A build is identified by two whole numbers, `MAJOR.MINOR`.

- **The major** is the version of the generic model, declared as `version` in `meta-model/data/model.csv`. It goes up when the model itself changes.
- **The minor** is how far one organisation's tailoring has moved *since that generic version*, declared as `adjustment` in `profiles/<organisation>/profile.csv`. The generic build is always `MAJOR.0`.

```
profiles/acme/profile.csv

key,value
organisation,Acme Cloud Engineering
for_generic,1
adjustment,3
```

`for_generic` is what makes the pair trustworthy. When the generic model is bumped to 2, a profile still saying `for_generic,1` no longer builds: the build stops and asks you to read what changed in the model, decide what the profile still needs, then set `for_generic` to 2 and `adjustment` back to 0. The reset is the point. `2.0` means "generic 2, nothing adjusted yet", and `2.3` means three rounds of tailoring have happened since generic 2 — which is a question people actually ask, and which a number that merely counted upward forever could not answer.

Both numbers are set by hand, because a version is a claim that something is ready, not a count of commits. Every generated document carries its version, and the organisation's name when it has one, in the title block.

**What raises the number, and when a folder is closed.** Any change to a value or to a table raises the version. A change to layout or wording does not: it is rebuilt into the newest version folder only. A version folder is **final once a newer version exists** — after that it is never rebuilt, even for a layout fix, because someone may have been graded against the documents in it. Until a newer version exists, the newest folder is rebuilt in place as often as needed.

Bumping the generic model to `N` means: edit `version` in `model.csv`, rebuild, and update the references to `dist/generic/<version>/` in `Project definition.md` and `meta-model/Methodology.md`. Old version directories stay where they are; nothing rewrites them.

**Which machine makes the PDFs.** Whichever machine runs the build. Page breaks and page counts still depend on the fonts installed, so two machines produce slightly different PDFs from the same data; that is accepted for now, because the documents are for human review and the content is what is being agreed. Shipping one font with the repository would settle it, and is not worth doing yet.

What changed in the model between two versions is listed by a script, row by row, from the data and the text and not from the generated pages:

```bash
python tools/model_diff.py <old> <new>      # two git revisions, or folders holding a copy of the repository
python tools/model_diff.py <old>            # against the working folder
```

Its output is the generated half of a changelog. The other half is a written account of what the release means, which no script can supply.

### The containment rule

**Everything specific to an organisation lives inside that organisation's profile directory and its output directory. Nothing specific to an organisation appears anywhere else in the tree — not in the generic data, not in the generic text, not in the research notes, not in this file, not in a commit message.**

Two reasons. The generic model stays reusable and stays publishable. And the separation is checkable: one `git grep` over everything outside `profiles/` and `dist/` either finds a name that should not be there, or it does not.

This also means a profile is never the place to fix a general problem. If the generic model is wrong, correct `meta-model/data` so that every reader of the model benefits; a profile is only for what is genuinely local.

"Specific to an organisation" means more than its name. A host, a runner, a login, a folder on someone's machine, and the shape of one employer's job architecture are all specific, and none of them belongs in the shared model.

**The rule is checked, not only stated.** `tools/containment.py` looks through the files git tracks or is about to add, and through every commit message and author identity, for two things: terms from a local list, and a few generic traces that are wrong in any shared file, such as a link to a local file or a home folder.

| Piece | What it does |
|---|---|
| `.containment-terms` | The local list: one regular expression per line, naming what must not be published. It is in `.gitignore`, and the check fails if it is ever tracked, because a published list would itself be the leak |
| `python tools/containment.py` | Checks the whole checkout. The build runs it as its last step |
| `python tools/containment.py --install-hooks` | Run once in every clone. Git then runs the check before each commit (the staged files and the message) and before each push (everything the push would add) |

The paths where an organisation's content belongs, `profiles/<name>/` and `dist/<name>/`, are left out of the check; `dist/generic/` is not. A hook refuses to run without a local list, so that it never passes blind; an empty list is allowed and checks the generic traces only. The check reads text, the links and metadata of a PDF and the parts of a spreadsheet. It cannot read words inside an image.

## 4. Release notes

**Every version ships release notes.** They have two halves, and the split is the point:

- **What the release means**, written by hand, in `meta-model/releases/<version>.md`. A release needs someone to say what it is for and what to be careful of; no generator can do that.
- **What changed**, generated from the model on every build by `tools/model_diff.py`. It compares the two states row by row, matching rows on the key columns the build declares, so an edited row reads as a changed value and not as one row removed and another added.

Written beside each other, the two cannot drift: the mechanical half is regenerated from the data every time, and if the narrative stops matching it, that is visible on the same page.

**What the notes cover is the model, and only the model**: `meta-model/data`, the prose in `meta-model/text`, and the method in `meta-model/Methodology.md`, which is compared section by section because it is prose. A profile's notes additionally cover that profile's own rows.

**What they never cover** is how the model is made: the build script, the tooling, the publishing pipeline, and the project's own working rules. Those change constantly and mean nothing to someone reading a role definition. If you find yourself wanting to mention one in a release note, it belongs in `agents/project_history.md` instead.

Each version's baseline — the state it is compared against — is declared in `meta-model/releases/baselines.csv`, and each release is tagged in git, so a comparison is reproducible rather than an exercise in archaeology:

```bash
python tools/model_diff.py v1 v2        # between two releases
python tools/model_diff.py v2           # a release against the working folder
```

The notes are published with the build, as the fourth document and the fourth tab, so a reader who opens a role definition can see what changed since the last version without leaving the page. Each build also writes a `release-summary.md`, which the published index shows under every version.

A profile's notes go in `profiles/<organisation>/releases/<version>.md` and stay in the private repository, as everything else about that organisation does.

## 5. Two repositories

The generic model is public. A tailored copy is not. They are kept in two repositories that share one history:

| | Holds | Remote name in a tailored clone |
|---|---|---|
| **Shared repository** | The generic model and the generic documents. No profiles. | `upstream` |
| **Tailored repository** | Everything above, plus one or more profiles and their output. | `origin` |

Work flows one way. The meta-model is improved in the shared repository; the tailored repository takes those improvements and rebuilds its own documents from them. Nothing a profile adds ever travels back.

In a tailored clone, syncing is:

```bash
git fetch upstream && git merge upstream/main
python meta-model/build/build.py --profile <organisation>
git add profiles dist && git commit && git push    # push goes to origin, the tailored repository
```

Because a profile only ever writes to paths the shared repository does not have, this merge touches the model's inputs and never the profile's output. It stays a clean merge however far the two drift.

### Guarding the boundary

Git cannot filter content per remote: a branch either carries the profile commits or it does not. The separation is therefore a property of discipline, not of configuration, and it is worth making the mistake hard to commit:

```bash
# in a tailored clone — make the shared remote pull-only
git remote set-url --push upstream DISABLED-pull-only-on-this-machine
```

`git fetch upstream` still works; `git push upstream` fails before it can send anything. Improvements to the generic model are then made from a clone of the shared repository, which is where they belong anyway.

A profile must also set its own `repo_url`, in `profiles/<organisation>/data/model.csv`. The links in a generated HTML page are absolute, built on that value; left at the generic one, every link in a tailored document would point into the public repository, at paths that exist only in the private one, with the profile's name in each of those public URLs. The build refuses to run a profile that has not changed it.

## 6. Publishing to GitLab Pages

The two publishing files, `.gitlab-ci.yml` and `ci/pages.py`, are deliberately **not** tracked here; `.gitignore` lists them. They do nothing in a repository hosted on GitHub, and the pipeline names a runner that belongs to one organisation, which is the kind of detail the containment rule above keeps out of the shared model. Their last tracked version is in commit `1bac00d`, which is where to recover them from. In that version the runner's name is a placeholder, `RUNNER_TAG`, to be replaced with your own.

GitLab runs a pipeline only from a committed `.gitlab-ci.yml`, so untracking the file everywhere would mean nothing ever publishes. A GitLab-hosted copy therefore keeps a branch of its own:

| Branch | Carries | Pushed to |
|---|---|---|
| `main` | the model, the build, `dist` | both repositories |
| `gitlab` | `main`, plus the two publishing files | the private repository only |

`gitlab` is `main` with one commit on top that force-adds the two files past `.gitignore`. The pipeline runs on that branch by name rather than on whichever branch is the default, so the publishing arrangement does not depend on a project setting. Syncing it after work lands on `main` is:

```bash
git checkout gitlab && git merge main && git push origin gitlab && git checkout main
```

The one commit sits on top of each merge and the two files never enter `main`, so they cannot reach the public repository even by accident. Setting

```bash
git config remote.<public>.push refs/heads/main:refs/heads/main
```

makes that structural rather than careful: a push to the public remote can only ever carry `main`, whatever branch is checked out.

`.gitlab-ci.yml` publishes the contents of `dist` on every push to the default branch. A build at `dist/<name>/<version>` is served at `/<name>-<version>`:

```
<pages url>/                 an index of every profile and every version
<pages url>/generic-1.0/     the generic model, version 1
<pages url>/acme-1.3/        Acme Cloud Engineering, adjustment 3 to generic 1
```

Each address is permanent. A new version is published alongside the old one rather than over it, so a document that was circulated stays where it was found — which matters when the thing being published is a role definition someone may have been hired or graded against. `ci/pages.py` does the layout: it copies each build and writes the index at the root. Run it locally with `python3 ci/pages.py` to see exactly what would be served, in `public/`.

A bare `/<name>-<version>/` opens the build's own `index.html`, which is the one-page comparison. It and the other two documents each carry the same bar, so a reader moves between the three without going back to an index:

| Tab | File |
|---|---|
| One-page comparison | `index.html` |
| Role definition and skills | `role-definition.html` |
| Positioning overview | `positioning-overview.html` |

On screen the two prose documents are laid out for a wide display: the sections run down the left in a list that sticks as you scroll and marks the one you are reading, the prose is held to a readable measure, and tables take the rest of the width, which is where the A4 column cramped them most. The section list is built from the headings, and marking the current one is the only JavaScript in the documents — without it the list still works, it simply does not follow.

The printed page is a different medium and is set for A4, so every screen rule sits inside `@media screen` and the PDFs are unaffected by anything above. The bar is navigation rather than content, so it too is hidden when the page is printed and does not appear in the PDFs. Each document exists as HTML for reading in a browser and as PDF for circulating; the two role documents are also written as markdown for reading in the repository. All of them are rendered from one text and the PDF is printed from the HTML, so the three cannot disagree. The one-page comparison is a visual layout and has no markdown form.

Links inside a published document are relative, so a build is self-contained: it can be served from anywhere, or opened straight off disk, without a repository behind it. Only links to files that live in the repository and not in the build — the research report, the two indexes — are absolute, and those are built on the profile's `repo_url`.

The PDFs are the exception. A PDF is read away from the build, and a relative link printed into one becomes a file path on the machine that ran the build. So every link in a PDF is absolute and built on `repo_url`, and the build fails if a PDF holds a link to a local file.

The job copies the committed `dist`; it does not run the build. What is published is therefore what was reviewed and merged, and the pipeline needs neither the Python dependencies nor a browser.

**Pages has one access setting for the whole site.** Everything published shares it, so it has to match the most restricted profile present — one tailored profile makes the entire site as confidential as that profile. It is set under *Deploy → Pages* in the project settings, and it is worth confirming before the first tailored profile is merged rather than after.
