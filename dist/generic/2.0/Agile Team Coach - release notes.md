# Release notes

The model is at version 2. Each version is described twice over: what the release means, written by hand, and what changed in it, generated from the model so that the two cannot disagree.

## Version 2

*Released 8 December 2026. Previous: version 1, 7 December 2026.*

### What this release is

The model gained a second scale. Until now it could say how deep a person's skill is and how far
a role reaches, but not what the job is worth to an employer — although hiring and grading is
one of the four uses it claims. Each role now carries a job level as well.

Three new tables hold it: the three career tracks, the six levels of the professional track on
scope, complexity and impact, and where each of the four roles sits. They are read and checked
by the build and shown in the model document and the spreadsheet.

### The mapping

| Role | Typical | Range |
|---|---|---|
| Scrum Master | 3 | 3 to 4 |
| Agile Team Coach | 4 | 3 to 4 |
| Agile Coach | 4 | 4 to 5 |
| Enterprise Agile Coach | 5 | 5 to 6 |

Three things follow from it, and they came out of the mapping rather than being put into it.

**Level 3 is the career level** — the point of full autonomy, past which progression is not
expected of a complete career — and it is where the ordinary Scrum Master sits. A competent
Scrum Master is therefore already at a level many employers treat as a career in itself, and
every rung above it, the Agile Team Coach included, is elective.

**The ladder is not a ladder of levels.** Four roles occupy three levels, and a senior Scrum
Master shares one with a fully performing Agile Team Coach. That is the market's Senior Scrum
Master title stated as a grade instead of argued about: it is the Agile Team Coach's job under
another name. The first step is therefore largely lateral, and the model's claim that it is the
largest step now means the largest change in the content of the job, not in seniority.

**Reach grows about two and a half times faster than grade.** Across the ladder reach runs from
one team to dozens, five steps, while the job level runs from 3 to 5, two. A job architecture
prices resource ownership and decision rights; this family declines both by design and is
advisory at every level, buying its levels with the altitude of its clients instead. That also
sets the ceiling: purely advisory work runs out at level 5, and level 6 is reached only where
the role leads a function rather than advising one.

### The other change

**The Scrum Master is no longer an entry role.** Its track record asked for no experience at
all, taken from a certification that has no prerequisite. It now asks for two years. The role is
not entered at the start of a career; people requalify into it carrying experience from
somewhere else, which is why the profession has no junior rung and why it calibrates where it
does. Whether those years are general delivery experience or time already spent as a Scrum
Master is deliberately left for a profile to settle, because the answer differs by employer.

### What to be careful of

Every value in the three new tables is marked `proposed` and awaits review. The level
descriptions are this model's own wording: the method's own descriptions are not public and are
not reproduced. The management title beside each professional level is left empty on purpose —
the method calls its own pairing a sample, and which professional level equals which management
title is configured per employer, so it belongs in a profile and not here.

The ceiling is left open at level 6 for the same reason. An organisation with no role that leads
an agile delivery function caps itself lower in its own profile; writing that cap into the
generic model would publish one employer's shape as the standard.

## What changed in the model

Compared with version 1. The first ordinary release: an existing model gaining a dimension.

Summary: 3 tables added, 0 tables removed, 0 tables restructured, 13 rows added, 0 rows removed, 8 values changed; 0 text file(s) changed; 1 change(s) to the method.

### The model

#### `job_levels.csv` (new table, 6 rows)

Columns: `track_id`, `level`, `name`, `scope`, `complexity`, `impact`, `experience_from_years`, `career_level`, `comparable_management`, `basis`, `source`.

#### `job_tracks.csv` (new table, 3 rows)

Columns: `track_id`, `order`, `name`, `individual_contributor`, `holds_the_ladder`, `definition`, `basis`, `source`.

#### `market.csv`

| Row | Column | Before | After |
|---|---|---|---|
| years_experience | reading | Scrum Master adverts ask for more years than an entry role suggests, because many are for senior positions. The model's track record proposes 0, 2, 5 and 8 yea… | Scrum Master adverts ask for several years of experience, and many are for senior positions. This supports the decision that the role is not entered at the sta… |

#### `model.csv`

| Row | Column | Before | After |
|---|---|---|---|
| version | value | 1 | 2 |
| date | value | 2026-12-04 | 2026-12-08 |
| scope | value | All 14 capability areas (facilitation, coaching, team development, mentoring and teaching, agile and lean practice, ways-of-working design, delivery and projec… | All 14 capability areas (facilitation, coaching, team development, mentoring and teaching, agile and lean practice, ways-of-working design, delivery and projec… |

#### `role_job_levels.csv` (new table, 4 rows)

Columns: `role_id`, `track_id`, `typical_level`, `min_level`, `max_level`, `accountability`, `condition_for_max`, `basis`, `note`.

#### `role_track.csv`

| Row | Column | Before | After |
|---|---|---|---|
| SM / practice | amount | 0 | 2 |
| SM / practice | statement | None. The Scrum Master is the entry role of the ladder. | Two years of professional experience in delivery or a comparable setting. |
| SM / practice | basis | sourced | decided |
| SM / practice | source | The Certified ScrumMaster of Scrum Alliance has no experience requirement. | Decided by the project owner on 8 December 2026: the Scrum Master is not an entry-level role, and two years is the realistic market requirement. Market standar… |

### The text of the role documents

No change.

### The method

| Section |  |
|---|---|
| 4.5 Depth of skill and job level are two scales | new |
| 5.3 Scope, complexity and impact | new |
| 8.5 Where the roles sit in a job architecture | new |
| 13.1 Profiles and versions | new |
| 15. What changed between versions | new |
| Role meta-model: methodology | amended |
| 1. What this is | amended |
| 8.2 What a role profile holds | amended |
| 8.4 The ladder | amended |
| 10.4 Hiring and grading | amended |
| 13. Data layout and checks | amended |
| 14. Basis tags and changes | amended |
| 16. What the version 0.2 pilot showed | amended |
| 15. What changed from version 0.1 | removed |

## Earlier versions

### Version 1

*Released 7 December 2026. Previous: version 0.1, 2 December 2026.*

#### What this release is

The first complete model. Version 1 is not a change to something that existed before — it is the
whole of the first week's work, from a methodology with a three-item pilot to a model covering
all 14 capability areas, with the role documents generated from it rather than written beside
it. The generated half of these notes reads as a model being built, not edited: around 1,400
rows added across 32 tables.

It also settles the numbering. The model had run 0.1 to 0.8 while it was being drafted. It was
renumbered to a whole 1 so that a build is identified by two numbers, one for the model and one
for how far a profile has been adjusted since it. Nothing about the model changed in that step.

#### What it contains

**A model held once, as data.** The 14 capability areas, their levels and the skills under them,
the reach scale, the second pillar, the methods requirement and the track record. Everything a
reader sees is generated from `meta-model/data` and `meta-model/text` by one script, so no view
can drift from the model.

**Four roles described from one structure.** Scrum Master, Agile Team Coach, Agile Coach and
Enterprise Agile Coach, each with an entry profile and a full profile, mandatory and elective
areas, and the step from one role to the next calculated rather than written.

**The documents generated.** The one-page comparison, the positioning overview and the role
definition stopped being hand-written and became output. The build checks the model before it
writes anything, so a failed build means the model is inconsistent rather than the generator
broken.

**Tailoring and versioned output.** A profile in `profiles/NAME` adjusts the model for one
organisation row by row, and every build writes to `dist/NAME/VERSION` so that a published
document keeps its address.

#### What changed during the 0.x drafts

The structure was rebuilt once, after the first pilot was reviewed. That review is the reason
the model has the shape it has:

| Version 0.1 | Version 0.2 | Why |
|---|---|---|
| Five families of dimensions | Six kinds of thing | The families mixed what a person can do, what a role is given and what has happened |
| Depth and reach as two independent values | Skill enables reach: a minimum level per reach step, and skills that exist only at larger reach | A larger reach needs better skill; the relation runs one way |
| A level described by skill alone | A level as skill, behaviour and outcome | A capability can be declared or observed, and observed outcomes are the stronger evidence |
| Five levels of depth for every skill | Levels 1 to 4 for skills; level 5 as a distinction for the whole person | Level 5 needs a second pillar, which lies outside any one skill |
| Skills listed as in the Skills index | Skills arranged along a work cycle | The work has an order, and owning more of it is what a higher level means |
| One gate for a role | Two gates: entry and confirmation | A person can be ready before having had the chance to prove it |
| Methods mastered and experience as dimensions | Both derived from other items | They are counts and records, not things in their own right |
| A causal loop diagram with numeric gain ranges | A conceptual system map with strong, moderate and weak links | The map is a thinking aid; numbers suggested a precision that does not exist |

The remaining drafts filled the structure in: the capability areas in four batches (0.3 to 0.6),
then the track record, the market comparison and the system map (0.7), then the role documents
generated from the model (0.8).

#### What to be careful of

Everything in the model is a first draft awaiting review. The levels, the mandatory and elective
split, the second pillar, the track record and the confirmation periods are proposals, and the
`basis` column on every row says whether it came from research, from the workshop board, from a
decision, or from the model's own reasoning.
