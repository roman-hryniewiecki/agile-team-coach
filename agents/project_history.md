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
- `tools/containment.py` checks that nothing specific to an organisation is about to be shared,
  on every build, commit and push. `tools/model_diff.py` lists what changed in the model
  between two versions.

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

### Release notes, as a standing rule (9 December 2026)

A version that cannot say how it differs from the one before it is hard to adopt and impossible
to review. Every version now ships notes in two halves: what the release means, written by
hand in `meta-model/releases/`, and what changed, generated from the data on every build. The
split is the whole idea — a release needs someone to say what it is for, and the mechanical
half has to be incapable of drifting from the model.

Decisions taken with it:

| Decision | Chosen | Why |
|---|---|---|
| What the notes cover | The model, its prose and the method. **Never** the build, the tooling, the pipeline or these working rules | Those change constantly and mean nothing to someone reading a role definition. This file is where they belong |
| What version 1's notes describe | The whole 0.1 to 1 arc | Version 1 was a renumbering of 0.8, so comparing those two says only that the number changed. The useful statement is that version 1 is the model being built, around 1,400 rows across 32 tables |
| Where they are read | A fourth document and a fourth tab in every build | Somebody holding a role definition is exactly the person who needs to know what moved since the last one |
| The cumulative history | Inside the build output, not a file at the repository root | A generated file outside `dist` would break the line between what is written and what is generated. The repository's own record is the written narratives |
| Baselines | Declared in `meta-model/releases/baselines.csv`, releases tagged in git | Otherwise every comparison starts by rediscovering which commit was which, and the rule decays |

Two things found on the way. The comparison tool crashed on any range reaching back past a
change in the shape of a table: it fell back to a key column from the newer side and then
looked for it in the older rows. It now reports such a table as restructured, which is the
honest answer — between those two states the table was rebuilt, not edited. And the method
document held a table comparing versions 0.1 and 0.2, which was release-note content in the
wrong place; it has moved into the notes for version 1.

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

A fifth decision followed, which changes what the generic model contains rather than how it is
built.

| Decision | Chosen | Why |
|---|---|---|
| Where the four roles sit in a job architecture | **The generic model gains a job-leveling dimension**, taken from the Radford methodology | Radford is a published commercial standard that a large part of the technology industry levels against. A model that defines four roles but cannot say what level any of them is cannot be used for the two uses it claims — hiring and grading. Nothing about it is local to one employer, so it belongs in the generic model and not in a layer |

The methodology divides work into three core career tracks and levels each one on a handful of
criteria. The model describes a level on three of them — scope, complexity and impact (see the
correction under "built", below). Those three are close to one-for-one with the triplet the model
already uses for a level: reach, skill and outcome. That correspondence is why the fit is
possible at all, and it is the thing to check first if either scale is ever changed.

The mapping, settled after three rounds of calibration:

| Role | Typical | Range |
|---|---|---|
| Scrum Master | 3 | 3 to 4 |
| Agile Team Coach | 4 | 3 to 4 |
| Agile Coach | 4 | 4 to 5 |
| Enterprise Agile Coach | 5 | 5 to 6 |

Professional levels 1 and 2 sit below the profession: there is no junior rung, because nobody
enters this work at the start of a career. Level 6 is reachable but conditional — see the
ceiling, below. A senior first role and a full second role land on the same level, which is
the single most consequential thing in the table.

A first attempt put every role a rung higher and claimed an exact match between the methodology's
entry experience for each level — under two, two, five and eight years — and the track record the
model already asked for to enter each role: nought, two, five and eight. The match was an
artefact of reading two different counts as one. The methodology counts a whole career; the
track record counts years in the role before. Discarding it was the thing that made the mapping
right.

What holds instead explains rather than coincides. **The profession is entered mid-career.**
Nobody takes this work as a first job; people requalify into it carrying experience from
somewhere else. The first role is calibrated at a level that asks around five years of related
professional experience while asking only about two in the role itself, so the difference — some
three years of prior career — is the offset that makes the calibration work. The in-role figure was
settled on 8 December 2026: two years, decided by the project owner as the realistic market
requirement, because the first role is not an entry-level role. It replaces the nought the track
record stated until then, which had come from certification gates. The prior-career offset is
still to be derived from the advert sample.

A claim recorded here earlier, that the methodology's six steps of who a job interacts with line
up one for one with the model's six reach values, is **withdrawn**. They do not line up. Across
the ladder reach runs from one team to dozens, five steps, while the job level runs from 3 to 5,
two steps.

The mismatch is the finding. **Reach grows about two and a half times faster than grade in this
profession**, and there is a reason for it rather than an accident. The methodology prices
resource ownership and decision rights. This family declines both by design: it is advisory at
every level, and what changes as it climbs is who is advised and about what, not what it is
accountable for. So it buys its levels with altitude of client instead of span of control, and
altitude is cheaper. That single fact explains the compression, explains why the ceiling falls
where it does, and explains the title chaos the project started from — when four genuinely
different jobs are squeezed into three grades, titles end up doing the work the grades are not.

**The ceiling.** Pure advisory work runs out at level 5. Level 6 is reachable only where the
role stops advising a function and starts leading one — a head of agile delivery, which is a
different job rather than a further rung of the same one. The generic model therefore allows 6
and marks the condition; an organisation with no such position caps itself lower in its own
layer. Writing the cap into the generic model was considered and rejected: the containment rule
catches an organisation's name, not its shape, and a ceiling borrowed from one employer would
have been exactly that.

Three things it gives the model that it did not have:

- The ladder is an **individual-contributor** ladder. The methodology's other two tracks are
  management and support, so the step out of the fourth role is a change of track, not a fifth
  rung. The model could not say that before. The upper two roles can be held on either track at
  the same grade; which track a position sits on follows the job — whether it carries hiring,
  pay and performance — and never the person holding it. The two are the same grade bought two
  different ways, one by advising and one by owning.
- The methodology names one level **Career**: the fully qualified professional, who works
  independently. Many employers treat it as a level at which a whole career can be spent; the
  methodology itself does not say that progression stops there. It is the level the first role
  sits at. A good Scrum Master is therefore already at a level where a career can be complete,
  and every rung above it — the Agile Team Coach included — is elective. That is the most
  uncomfortable thing the model now says, and the one it can best defend.
- **The ladder is not a ladder of levels.** The first two roles sit at a comparable rung: a
  Senior Scrum Master doing individual-contributor work and an Agile Team Coach are the same
  calibre of person. What separates them is the job — any method rather than Scrum, four to six
  teams rather than one, managers among the clients — so the first step is mostly *lateral*.
  Job level and position on the ladder are two things that correlate and do not coincide, and
  the model has to carry both.

That last one restates the project's claim that the first step is the largest. It is the largest
change in the content of the job, not the largest rise in seniority. It also raises what the
redistribution has to achieve: if the two roles are at a comparable rung, the difference has to
be legible in which skills each one needs, or the model cannot tell them apart at all.

Costing: the mapping needs no change to any skill level. Depth is already capped at 4 for every
role, and what rises along the ladder is reach and outcome. The addition is new tables and new
views, and nothing existing moves.

Settled on the vocabulary: the generic model keeps the three tracks and plain level numbers, and
shows the three side by side as one picture of growing reach and impact. The milestone prefixes
that group levels across tracks are one organisation's construct, not the methodology's, and
belong in a layer.

Checked publicly: the alignment of levels across tracks is the methodology's own — it combines
individual contributors and managers into shared grades where the market prices them alike — so
it may be stated generically. The specific pairing of which professional level equals which
management title is configured per employer and belongs in a layer. The generic table keeps the
column for it and leaves it empty.

What was open before the rows were written, and where each point stands now:

- The years. Both the in-role figure for the first role and the prior-career offset come out of
  a count of stated experience across the advert sample, which has not been done. The
  in-role figure no longer waits for it: it was decided on 8 December 2026 (above). The offset
  still does.
- A durable public citation for the level labels. The methodology's own 2015 and 2018 papers
  have been retired behind redirects. Failing one, the generic model describes six professional
  levels in its own words and cites the methodology for the approach only. **Found** on
  8 December 2026: a presentation by the methodology's owner and a reproduction of its sample
  career ladders both list the tracks and the names of the levels, so the generic model uses
  those names. What a job at each level looks like stays in the model's own words, because the
  methodology's descriptions are not public. The sources are in
  `research_notes/Meta-model sources/job_leveling_sources.md`.
- Notation. `P1` and `P2` already mean pillar levels in section 8.4 of the methodology, so the
  professional levels cannot be written the same way. Spelling them out, and using a distinct
  identifier in the data, costs nothing and avoids overloading the letter in the one document
  that defines both. **Done:** the data holds a track and a level number in two columns.
- Whether the coaching hours — a hundred, a thousand, two thousand — stay stated as entry gates.
  They are credential thresholds, which are evidence that someone has practised rather than a
  condition of being hired, and the table presents them as the latter.

Two scales now run side by side and must not be merged: depth of skill is 1 to 5 after Dreyfus
and describes a person's command of one capability; the job level describes the job. A role has
both, they move together, and neither is derived from the other.

Two consequences worth stating, because they are easy to miss:

- **Order matters.** The generic redistribution has to land before the layers are built. A generic
  bump invalidates every layer beneath it by design, so building layers first would invalidate
  them immediately.
- **A layer's tables need a generic way into the prose.** The marker that renders one is written
  so that `build.py` never learns an organisation's vocabulary: the mechanism is shared, the
  table and the words around it belong to the layer.

## 8 December 2026 — built: version 2, job levels in the build, containment checked

### Version 2

The first role's experience changed in the data and three tables were added, so the generic
model moved from version 1 to version 2 and is built into `dist/generic/2.0`. `dist/generic/1.0`
stays as it stood on 7 December. A folder that changes under an unchanged number cannot be
compared with anything, and comparing two versions is what the folders are for.

### The job-level tables are read by the build

The three tables arrived as data that nothing read: no check, no view, no way for a profile to
adjust them. The build now loads them, declares their key columns so that a profile can adjust
them, holds them together with two checks, and shows them in the model document and the
spreadsheet. The role documents and the one-page comparison do not show a job level yet.

The tables were then checked against what is published about the methodology, and corrected
where they said more than that:

| Was | Is | Why |
|---|---|---|
| Levels named "Professional 1" to "Professional 6" | The methodology's own names: Entry, Developing, Career, Advanced, Expert, Principal | A public source for the names was found, which was the condition recorded above |
| A management title beside professional levels 3 to 6 | The column is kept and left empty | The decision above already put the pairing in a layer. One of the titles was not the methodology's at all, but one employer's |
| Years of experience as text, attributed to the methodology | Whole numbers, marked as the pattern most often published | The methodology does not publish them, and a number can be checked: it must not fall as the level rises |
| "Scope, complexity and impact" presented as the methodology's three dimensions | Presented as three of its five published criteria. Knowledge and autonomy are already carried by the capability areas and the skill levels | The public description names five |
| "Progression is not expected past the career level", attributed to the methodology | Stated as how many employers use that level | No public source of the methodology says it |

### Containment is checked, not only stated

Rule 1 below was broken twice without anyone noticing. Documents printed from pages with
relative links carried the path of a home folder on the machine that printed them, and one
commit title named a build runner. Neither holds an organisation's name, which is why reading
for a name did not find them.

`tools/containment.py` now looks for two things: terms from a list that each clone keeps for
itself and never commits, and a few traces that are wrong in any shared file, such as a link to
a local file or a home folder. It reads inside PDF and spreadsheet files. It runs as the last
step of every build, and `tools/hooks` runs it before a commit, on the commit message, and
before a push, where it reads every file version and message that the push would publish. The
list of terms is local on purpose: a list of what must not be published would itself publish
it.

The shared history was rewritten once, on 8 December 2026, to take the two traces out. Every
commit from `f7264d6` onward has a new number, and the numbers in this file and in `README.md`
are the new ones. A clone made before that date has to be reset to the new branch. Merging it
would bring the old commits back.

### Smaller changes

- `tools/model_diff.py` lists what changed in the model between two versions, row by row. It is
  the generated half of the changelog decided above, built now because version 2 needed it.
- The model document linked to the methodology through a path that stopped existing when the
  output moved to `dist`. The build now checks every relative link in every markdown file it
  writes.
- The build lists every problem it finds before it stops. The documentation said it stopped on
  the first.

## Rules that have to keep holding

1. Nothing specific to an organisation outside `profiles/<name>/` and `dist/<name>/` — including
   in commit messages and in the history of a file. `tools/containment.py` checks it; the hooks
   in `tools/hooks` have to be installed in every clone that can push to the shared branch.
2. A profile sets its own `repo_url`.
3. Generated output is never hand-edited; the fix belongs in the data, the text, or a profile.
4. The machine that runs the build makes the PDFs. Fonts differ between machines, so page breaks
   and page counts differ a little; that is accepted while the documents are for human review and
   the content is what is being agreed. Churn that is nothing but re-flow is discarded rather than
   committed. Shipping one font with the repository would remove the difference and is not worth
   doing yet.
5. **Every `source` in the generic model is publicly reachable.** A citation that resolves only
   inside one organisation is the containment rule broken in the one column nobody greps. Where
   a standard is learned from an internal document, the generic model cites the standard from
   its public description and restates it in its own words; the internal document is cited in
   the layer that holds it.
6. A layer's reference material stays out of git. The rows derived from it, and a citation by
   title and address, are what gets committed.

## 11 December 2026 — the open decisions of the 8 December review closed

The nine decisions left open in `reports/Project state review 2026-12-08.md` §8 were taken by the
project owner. Decision 1 had already been taken on 8 December.

| No. | Question | Decided |
|---|---|---|
| 2 | How the Scrum Master's two years are counted, against a level the method describes as reached after about five | Option (a): the years are time in the role or close to it, on top of an earlier working career. Written into the statement in `role_track.csv` and into methodology 8.1. The owner notes that a profile will override the figure anyway |
| 3 | Is the track record a condition of entry or of confirmation | Split. Time in practice is asked on entry — it is what a candidate brings. Hours, breadth and changes are asked at confirmation — they are what the role is given a chance to show |
| 4 | A management title beside each professional level | Dropped. Titles and ranks are not what this model is for. `comparable_management` stays empty, and a profile fills it if an employer wants it. The four role names are themselves well-formed titles |
| 5 | Show the job level in the role definition, the overview and the one-page comparison | No. The role name carries what a reader needs. The job level stays in the model document and the data, where hiring and grading can find it |
| 6 | Give the job level a place on the system map | Yes. Placed on the reach of the work and the perceived value of the role: those are what an employer pays the job for. The build's coverage check now covers it |
| 7 | What level 5 takes for an Agile Coach | The proposed wording accepted as written: the clients are the leaders of a function, and the advice covers more than one department |
| 8 | What raises the version, and when a folder is closed | As proposed. Any change to a value or a table raises it; layout and wording do not, and are rebuilt into the newest folder only. A folder is final once a newer version exists. Written into the README and methodology 13.1 |
| 9 | Which machine makes the PDFs | The machine that builds. Presentation is not the thing being agreed yet; a shipped font can settle it later. Rule 4 below rewritten |
| 10 | Make "the Scrum Master is not an entry role" a check no profile can override | No. It is the owner's reading of market practice, and the market does otherwise often enough. Not something for this project to argue. It is flagged only if it starts to affect the meta-model, the job levels or the skills |

Decision 5 leaves the model holding something its most-read documents do not show. That is now a
choice rather than an oversight, and P5 of the review is closed, not deferred.

### The first profile: what was settled about where it lives

| Question | Decided |
|---|---|
| Where the profile's inputs live | Tracked in git, on the `gitlab` branch only. `tools/containment.py` already treats `profiles/` and `dist/<name>/` as the places an organisation's own content belongs, so this is the use it was designed for, not a loosening of it. The alternative — committing `dist/<name>/` while leaving `profiles/<name>/` on one laptop — is the same split that let `dist/generic/1.0` fall behind its data |
| The source documents behind a profile | Not committed. A `sources.md` in the profile cites each one by title, date and address. This is rule 6 below, applied for the first time |
| The directory name | Lower case, no spaces. `build.py` requires `[a-z0-9]+(-[a-z0-9]+)*` and rejects anything else before it loads a row, and the name becomes part of the published address |

The mechanism still to build: `profiles/` is excluded through `.git/info/exclude`, which is one
setting for the whole clone and cannot differ between branches. It has to become a `.gitignore`
rule instead — `/profiles/*` on `main`, and on `gitlab` the same with `!/profiles/*/` after it.
The negation has to stay generic: a `.gitignore` at the repository root is outside `profiles/`,
so naming an organisation in it would fail the containment check, correctly.

## Open

- Pages access control, before the first tailored profile is merged.
- No profile exists yet; the overlay has been exercised only against throwaway ones.
- The `.md` documents link out of the build and so do not resolve when served from Pages. They
  are for reading in the repository; the HTML is what Pages serves.
