# Release notes

The model is at version 3. Each version is described twice over: what the release means, written by hand, and what changed in it, generated from the model so that the two cannot disagree.

## Version 3

*11 December 2026. Previous: version 2.*

- The **track record is split across the two gates**: the years are asked on entry, the hours, breadth and changes at confirmation. Nothing in the record can now be demanded of someone who has not yet held the role.
- The Scrum Master's **two years are defined**: time in the role or close to it, on top of an earlier working career. That is what reconciles two years with a job level reached after about five — the role is entered mid-career.
- The **Agile Coach's level 5 has a condition**, like the other two roles with a ceiling above their typical level: the clients are the leaders of a function, and the advice covers more than one department.
- The **job level has a place on the system map**, on reach and on the perceived value of the role, so every element of the model is covered again.
- **Version rules written down**: any change to a value or a table raises the version; layout and wording do not. A version folder is final once a newer version exists.

### What to be careful of

- The job level is still shown only in the model document and the data, not in the role definition, the overview or the one-page comparison. That is now a decision: the role name carries what a reader of those documents needs.
- The management title beside each level stays empty, and the ceiling stays open at level 6. Both are configured per employer.
- Everything in the three job-level tables is still marked `proposed`.

## What changed in the model

Compared with version 2. Closes the decisions left open by the review of 8 December. Small in the data and settling in effect.

Summary: 0 tables added, 0 tables removed, 0 tables restructured, 1 rows added, 0 rows removed, 5 values changed; 1 text file(s) changed; 7 section(s) of the method changed.

### The model

#### `map_coverage.csv`

Rows added: `JOBLEVEL`.

#### `model.csv`

| Row | Column | Before | After |
|---|---|---|---|
| version | value | 2 | 3 |
| date | value | 2026-12-08 | 2026-12-11 |

#### `role_job_levels.csv`

| Row | Column | Before | After |
|---|---|---|---|
| AC | condition_for_max | (empty) | The clients are the leaders of a function, and the advice covers more than one department. |

#### `role_track.csv`

| Row | Column | Before | After |
|---|---|---|---|
| SM / practice | statement | Two years of professional experience in delivery or a comparable setting. | Two years in the role or close to it, on top of earlier working experience. |
| SM / practice | source | Decided by the project owner on 8 December 2026: the Scrum Master is not an entry-level role, and two years is the realistic market requirement. Market standar… | Decided by the project owner on 8 December 2026: the Scrum Master is not an entry-level role, and two years is the realistic market requirement. Market standar… |

### The text of the role documents

#### `role-definition.md`: 4 line(s) added or reworded, 4 removed or replaced

|  | Line |
|---|---|
| before | 1. **The entry gate** looks at demonstrated skill: the entry profile, the second pillar, the methods and the track record. |
| before | 2. **The confirmation gate** looks at observed results at the role's reach, within an agreed period. For the Agile Team Coach the period is {{period:ATC}} *(pr… |
| after | 1. **The entry gate** looks at demonstrated skill and at what the person brings: the entry profile, the second pillar, the methods, and the time already spent … |
| after | 2. **The confirmation gate** looks at observed results at the role's reach, within an agreed period, and at the rest of the track record — the coaching hours, … |
| before | 2. **Entering.** At the entry gate the person shows the mandatory areas in full and {{w:entry_electives:ATC}} of the {{w:elective:ATC}} elective areas, Scrum p… |
| before | 3. **Confirming.** Within {{period:ATC}} the coach shows results with {{reach:ATC}}: its own outputs, and results in the teams, which it shares with the teams … |
| after | 2. **Entering.** At the entry gate the person shows the mandatory areas in full and {{w:entry_electives:ATC}} of the {{w:elective:ATC}} elective areas, Scrum p… |
| after | 3. **Confirming.** Within {{period:ATC}} the coach shows results with {{reach:ATC}}: its own outputs, and results in the teams, which it shares with the teams … |

### The method

| Section |  |
|---|---|
| 15. What changed between versions | new |
| Role meta-model: methodology | amended |
| 8.1 A role has two gates | amended |
| 11. The system map | amended |
| 13.1 Profiles and versions | amended |
| 16. What the version 0.2 pilot showed | amended |
| 15. What changed from version 0.1 | removed |

## Earlier versions

### Version 2

*8 December 2026. Previous: version 1.*

- Every role now carries a **job level** as well as a skill depth, so the model can be used for grading and not only for development.
- Scrum Master 3, Agile Team Coach 4, Agile Coach 4, Enterprise Agile Coach 5, on the professional track; ranges overlap by one.
- Level 3 is the **career level**, and the ordinary Scrum Master sits there. Everything above it is elective.
- Four roles across three levels, so the ladder is **not a ladder of levels**. A senior Scrum Master and a full Agile Team Coach share one: the difference is the job, not the grade.
- **Reach grows about two and a half times faster than grade**, because the family is advisory at every level and a job architecture prices accountability.
- The **Scrum Master is no longer an entry role**: two years of experience, not none.

#### What to be careful of

- Every value in the three new tables is marked `proposed`.
- The level descriptions are this model's own wording. The method's own are not public and are not reproduced.
- The management title beside each level is left empty, and the ceiling is left open at level 6. Both are configured per employer and belong in a profile, not here.
- Whether the Scrum Master's two years are general delivery experience or time in the role is left for a profile to settle.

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
