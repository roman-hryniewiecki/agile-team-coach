# Release notes

The model is at version 2. Each version is described twice over: what the release means, written by hand, and what changed in it, generated from the model so that the two cannot disagree.

## Version 2

*8 December 2026. Previous: version 1.*

- Every role now carries a **job level** as well as a skill depth, so the model can be used for grading and not only for development.
- Scrum Master 3, Agile Team Coach 4, Agile Coach 4, Enterprise Agile Coach 5, on the professional track; ranges overlap by one.
- Level 3 is the **career level**, and the ordinary Scrum Master sits there. Everything above it is elective.
- Four roles across three levels, so the ladder is **not a ladder of levels**. A senior Scrum Master and a full Agile Team Coach share one: the difference is the job, not the grade.
- **Reach grows about two and a half times faster than grade**, because the family is advisory at every level and a job architecture prices accountability.
- The **Scrum Master is no longer an entry role**: two years of experience, not none.

### What to be careful of

- Every value in the three new tables is marked `proposed`.
- The level descriptions are this model's own wording. The method's own are not public and are not reproduced.
- The management title beside each level is left empty, and the ceiling is left open at level 6. Both are configured per employer and belong in a profile, not here.
- Whether the Scrum Master's two years are general delivery experience or time in the role is left for a profile to settle.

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

*7 December 2026. Previous: version 0.1.*

- The **first complete model**: 14 capability areas, four roles, entry and full profiles, and the step between roles calculated rather than written. About 1,400 rows across 32 tables — the generated list below reads as a model being built, not edited.
- The role documents became **generated output** instead of hand-written files.
- **Tailoring by profile**, row by row, and versioned output in `dist/NAME/VERSION`.
- **Renumbered from 0.8 to 1**, so a build reads as one number for the model and one for the adjustment. Nothing in the model changed in that step.

#### What to be careful of

Everything is a first draft awaiting review: the levels, the mandatory and elective split, the second pillar, the track record and the confirmation periods. The `basis` column on every row says where it came from.

#### The structure was rebuilt once, after the first pilot

| Version 0.1 | Version 0.2 | Why |
|---|---|---|
| Five families of dimensions | Six kinds of thing | The families mixed what a person can do, what a role is given and what has happened |
| Depth and reach as two independent values | Skill enables reach | A larger reach needs better skill; the relation runs one way |
| A level described by skill alone | A level as skill, behaviour and outcome | Observed outcomes are the stronger evidence |
| Five levels of depth for every skill | Levels 1 to 4 for skills; level 5 as a distinction for the whole person | Level 5 needs a second pillar, which lies outside any one skill |
| Skills listed as in the Skills index | Skills arranged along a work cycle | The work has an order, and owning more of it is what a higher level means |
| One gate for a role | Two gates: entry and confirmation | A person can be ready before having had the chance to prove it |
| Methods mastered and experience as dimensions | Both derived from other items | They are counts and records, not things in their own right |
| Numeric gain ranges on the system map | Strong, moderate and weak links | The map is a thinking aid; numbers suggested a precision that does not exist |

The remaining drafts filled the structure in: the capability areas in four batches (0.3 to 0.6), then the track record, market comparison and system map (0.7), then the generated role documents (0.8).
