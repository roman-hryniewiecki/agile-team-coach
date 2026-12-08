# Project state review, 8 December 2026

This review covers the work that reached the shared repository on 7 and 8 December 2026: what it changed, how version 2 of the model differs from version 1, what is inconsistent in the method and the build, and what I propose. No organisation is named in it.

Commit numbers are those of the history as rewritten on 8 December (section 3.3).

## 1. Summary

1. **The model gained a second scale.** Each role now has a job level: where the job sits in an employer's job structure. Skill levels describe a person; the job level describes the job. Until now the model could not say what level any of its roles is, although hiring and grading is one of its four uses.
2. **The Scrum Master is no longer an entry role.** Its track record asks for two years of professional experience, by your decision.
3. **The job-level tables arrived as data that nothing read.** No check, no document and no spreadsheet used them. The build now reads and checks them, and shows them in the model document and the spreadsheet.
4. **The tables were checked against what is published about the Radford (Aon) method.** Five things said more than the public sources support, and one management title belonged to an employer and not to the method. All are corrected, and the public sources are recorded.
5. **The model is rebuilt as version 2** in `dist/generic/2.0`. Version 1 stays in `dist/generic/1.0`. The method is version 0.7.
6. **The containment rule was broken twice without anyone noticing.** It is now checked on every build, commit and push. The shared history was rewritten to take the two traces out, and published on 8 December 2026 once you had confirmed it (decision 1). Every other clone has to be moved to it (section 3.3).
7. **Seventeen inconsistencies are fixed and sixteen are proposals.** The two that matter most concern the model itself: a Scrum Master with two years of experience sits at a level that usually asks for five, and the track record is defined as part of confirmation but worded as a condition of entry.
8. **Nine decisions wait for you**, in section 8. The first of the ten is taken.

## 2. What came in

Eight commits. Two were made on a side line and joined by a merge.

| Commit | Date | Kind | What it did |
|---|---|---|---|
| `1bac00d` | 7 Dec | Publishing | Set a runner tag for the pipeline that publishes the pages |
| `d4a69fd` | 7 Dec | Presentation | Laid the two role documents out for a wide screen, with a section list; put the role definition second in the bar |
| `907f119` | 7 Dec | Merge | Joined that line with the changes of 7 December made here |
| `6b7d215` | 7 Dec | Project record | README section 5: a private copy keeps a branch of its own for the publishing files |
| `4299cb4` | 7 Dec | Presentation | One frame of 1280 pixels for all three documents, so the bar does not move between tabs |
| `5bdc64f` | 7 Dec | Project record | New file `agents/project_history.md`: why the build, profiles, versions and publishing are shaped as they are, and six rules that have to keep holding |
| `6458236` | 8 Dec | Project record | Four decisions on layered tailoring, decided and not yet built |
| `9f451b7` | 8 Dec | Model and method | Three job-level tables; methodology sections 4.5, 5.3 and 8.5; Scrum Master experience from 0 to 2 years; a fifth decision |

By kind:

| Kind | Content |
|---|---|
| Model content | Three tracks, six professional levels, a typical level and a range for each role. Scrum Master experience 0 to 2 years |
| Method | Depth of skill and job level as two scales (4.5). Scope, complexity and impact (5.3). Where the roles sit in a job architecture (8.5). The grade as part of hiring and grading (10.4) |
| Presentation | Screen layout only. The printed documents did not change |
| Project record | The history file, and the publishing branch in the README |
| Decided, not built | Profiles that extend other profiles, to any depth. A layer may add tables and views. One version number per layer, such as `2.3.1`. A changelog made of a written account and a generated list |

## 3. How the state of the project changes

### 3.1 Before and after

| Part | On 7 December | Now |
|---|---|---|
| Model | Version 1, 4 December. 39 tables | Version 2, 8 December. 42 tables: `job_tracks.csv`, `job_levels.csv`, `role_job_levels.csv` are new |
| What a role is described by | Role side, profile in 14 areas, second pillar, methods, track record | The same, and a job level |
| Scrum Master | The entry role of the ladder; no experience asked | Not an entry role; two years of professional experience. Decided |
| Method | Version 0.6 | Version 0.7: the job level as a second scale |
| Checks in the build | 24 | 26, and two more that run on the output: every link in the generated markdown, and containment |
| Output | `dist/generic/1.0`, last rebuilt before the data changed | `dist/generic/2.0`, built from the current data. `1.0` kept as it was |
| Spreadsheet | 28 sheets; a different file on every build | 31 sheets; the same file on every build of the same model |
| Containment | A rule in the README | A rule with a check: `tools/containment.py`, three git hooks, the last step of the build |
| Changes between versions | Read from the git history | Listed row by row by `tools/model_diff.py` |
| Project record | `Project definition.md` and `README.md` | Also `agents/project_history.md`. The project definition is updated to 8 December |
| Screen layout | A4 width on every screen | Section list on the left, prose at reading width, tables at full width |

### 3.2 Scope of the role description

Nothing changes in the eight aspects of the role description. The job level is a ninth piece of information about a role. It is in the model document and the spreadsheet. It is not yet in the role definition, the positioning overview or the one-page comparison (decision 5).

### 3.3 The shared history

Two traces of one organisation had reached the public repository:

| Trace | Where it was | How it got there |
|---|---|---|
| The path of a home folder | Inside two PDF files, in three earlier commits | The PDFs were printed from pages with relative links. The browser wrote each link as a path on the machine that printed it |
| The name of a build runner | One commit title, and the pipeline file of that commit | Written by hand |

Neither holds an organisation's name. A search for the name finds nothing, in any file version or commit message. That is why reading for a name had not found them.

The history is rewritten. Eleven commits have new numbers, from `f7264d6` onward. Authors, dates and order are unchanged. The two PDF files in those three commits are replaced by the corrected prints, and the runner's name by a placeholder. The numbers cited in `README.md` and `agents/project_history.md` follow. The old history is kept in a local branch that is never pushed.

**The rewritten history replaced the old one on GitHub on 8 December 2026**, by a forced push that you confirmed (decision 1). What follows from it:

- Every other clone has to be moved to the new history, the private copy included. In a clone that tracks the shared repository as `upstream`:

  ```
  git fetch upstream
  git branch before-resync
  git rebase --onto upstream/main upstream/main@{1} main
  ```

  This replays only the commits the clone added itself. A plain merge would bring the old commits back. The publishing branch is then rebuilt on the new `main` in the same way.
- GitHub may keep the old commits reachable by their number for some time, for someone who already knows the number. Only GitHub support can remove them for good.

## 4. What I learned

### 4.1 About the roles

| Finding | What it means for the Agile Team Coach |
|---|---|
| Four roles occupy three levels. The typical levels are 3, 4, 4 and 5 | The ladder is not a ladder of grades. A role cannot be argued for by its grade alone |
| A senior Scrum Master and a full Agile Team Coach are both at level 4 | The first step is the largest change in the content of the job and almost no change in grade. What separates the two roles has to be visible in the skills each one needs: any method, four to six teams, the managers as clients |
| Reach rises five steps along the ladder; the job level rises two | All four roles advise and none owns resources. A job structure pays for ownership. The roles rise by the seniority of the people they advise |
| Advising ends at level 5 | Level 6 is reached only by leading a function, which is a different job. The step out of the fourth role is a change of track |
| Level 3 is the level of the fully qualified professional | A competent Scrum Master is already at a level where a career can be complete. Moving to Agile Team Coach is a choice, not an expected promotion |
| The Scrum Master role is entered with experience | The ladder starts above the bottom of the job structure. Levels 1 and 2 lie below it |

### 4.2 About the method the job levels follow

What is published and what is not, checked on 8 December. Details and addresses are in `research_notes/Meta-model sources/job_leveling_sources.md`.

| Element | Published | Note |
|---|---|---|
| Three core tracks: management, professional, support | Yes | An executive track sits above them |
| Six professional levels named Entry, Developing, Career, Advanced, Expert, Principal | Yes | The current form of the method adds a seventh |
| The criteria for a level | Yes: knowledge, complexity, impact, autonomy, scope | Five criteria. The model uses three of them |
| What a job at each level looks like | No | Sold to clients. The model's descriptions are its own |
| Years of experience per level | No | A pattern is widely repeated, without a source |
| Which professional level equals which management level | Only as a sample | Each employer sets it |

### 4.3 About the project

- **Two repositories, one history.** A public one holds the generic model. A private one adds profiles. Both agents can write to the public branch.
- **The next piece of work is layered tailoring.** It needs a redistributed generic model first, because a new generic version makes every layer under it out of date.
- **Containment is about more than a name.** A path, a runner, a title, or the shape of one employer's job structure all count. Once pushed, a trace is hard to take back.
- **Decisions are now recorded in three places:** `Project definition.md`, `agents/project_history.md` and the methodology.

### 4.4 About working on it

- The two machines differ: Python 3.9 here and a newer one there, and different fonts. A construct of the newer Python stops the build here, as happened on 7 December.
- `agents/project_history.md` has to be read before the build, the profiles or the publishing are changed.
- A PDF is a different file on every print, so it cannot show whether the output is current.

## 5. Version 1 and version 2 compared

"Old" is the state of 7 December (commit `51070f9`), built on this machine. "New" is `dist/generic/2.0`. Both were built here, so no difference comes from the machine.

### 5.1 The model data

From `python tools/model_diff.py 51070f9`: 3 tables added, 13 rows added, 8 values changed, no row removed, no change in the text of the role documents.

| Table | Change |
|---|---|
| `job_tracks.csv` | New. 3 rows: support, professional, management |
| `job_levels.csv` | New. 6 rows: the professional levels, each with scope, complexity, impact, usual experience and whether it is the career level |
| `role_job_levels.csv` | New. 4 rows, one per role |
| `role_track.csv` | Scrum Master, time in practice: amount 0 to 2; statement "None. The Scrum Master is the entry role of the ladder." to "Two years of professional experience in delivery or a comparable setting."; basis sourced to decided; source |
| `market.csv` | The reading of the years asked in adverts: it no longer says that the model proposes 0 years |
| `model.csv` | Version 1 to 2; date 4 to 8 December; the scope names the job level |

The job level of each role, as proposed:

| Role | Typical level | Seen from | To | What the highest level takes |
|---|---|---|---|---|
| Scrum Master | 3 | 3 | 4 | A senior individual-contributor position |
| Agile Team Coach | 4 | 3 | 4 | Nothing more |
| Agile Coach | 4 | 4 | 5 | Not stated |
| Enterprise Agile Coach | 5 | 5 | 6 | Leading an agile delivery function instead of advising one |

### 5.2 The generated documents

Version numbers, dates and folder names are set aside.

| Document | Lines | What a reader sees differently |
|---|---|---|
| Model document | 1,689 to 1,732 | A new part "Job levels" at the end of section 7. The Scrum Master's time in practice, twice. The reading of the advert years. Two more checks in section 15. A working link to the methodology |
| Positioning overview | 216, 2 changed | The Scrum Master's track record in the comparison table; the reading of the advert years |
| Role definition | 530, 1 changed | The Scrum Master's time in practice |
| Input mapping | 173, none changed | Nothing |

### 5.3 The spreadsheet

| | Version 1 | Version 2 |
|---|---|---|
| Sheets | 28 | 31: "Job tracks", "Job levels", "Role job levels" are new |
| Cells changed in existing sheets | | 6: four in "Track record", one in "Market signals", one in "Read me" |

### 5.4 Pages and PDFs

| Document | Pages | Words changed | Links | Links to a local file |
|---|---|---|---|---|
| One-page role comparison | 1 to 1 | 15 of 1,001 | 0 | 0 |
| Positioning overview | 8 to 8 | 96 of 4,976 | 15 | 0 |
| Role definition and skills | 18 to 18 | 16 of 9,692 | 12 | 0 |
| Role-to-space map | 1 to 1 | 15 of 1,500 | 0 | 0 |
| Ladder of steps | 1 to 1 | 0 | 0 | 0 |
| System map | 1 to 1 | 0 | 0 | 0 |
| Capability area pages | 14 to 14 | 0 | 0 | 0 |

The printed form is unchanged apart from the words that follow from the data. The four one-page views fit one page with the font of this machine and with Arial, which stands in for the font of the other machine.

On screen, the two prose documents changed: a section list on the left that follows the reader, prose held to a reading width, tables at the full width, and one frame for all three documents. Built and opened on this machine:

![The role definition in the new screen layout](Project%20state%20review%202026-12-08%20-%20screen%20layout.png)

### 5.5 The method

| Section | Change from version 0.6 to 0.7 |
|---|---|
| 4.5 | New: depth of skill and job level are two scales |
| 5.3 | New: scope, complexity and impact, and how they map onto reach, depth of skill and outcome |
| 8.2 | One sentence: a role also has a job level |
| 8.5 | New: where the roles sit in a job architecture, what is taken from the method and what is left to a profile |
| 10.4 | The grade as part of hiring and grading |
| 13 | Checks 25 and 26; the data layout names the three tables |

## 6. Inconsistencies

### 6.1 Fixed

| No. | Where | What was wrong | Why it matters | What I did |
|---|---|---|---|---|
| F1 | Build | The three job-level tables were read by nothing | A wrong value could not be caught, and no document showed the levels | Loaders, key columns for profiles, two checks, a part of the model document, three sheets |
| F2 | Output | `dist/generic/1.0` was older than the data. Model and method versions were not raised | The repository contradicted itself: the data said 2 years, the documents said none | Version 2 and method 0.7; `dist/generic/2.0` built |
| F3 | `job_levels.csv` | A management title stood beside levels 3 to 6. The history file had decided that this pairing belongs in a layer. One title was an employer's and not the method's | The shape of one employer's structure in the generic model | The column is kept and left empty. It is shown only when a profile fills it |
| F4 | Methodology 5.3, 8.5; history file | Three statements were given as the method's own and are not in any public source: three dimensions, a career that ends at level 3, the years of experience | Rule 5 of the history file: every source in the generic model is publicly reachable | Reworded as the model's reading. A source note with five references added |
| F5 | `job_levels.csv` | Levels were named "Professional 1" to "6" for lack of a public source | The names people know were missing | The method's names, now with a public source |
| F6 | Methodology 4.5 | A note said the data identifies a level as `PROF-3`. The data holds a track and a number in two columns | A reader looks for an identifier that does not exist | Note corrected |
| F7 | `job_levels.csv` | The experience column held "under 2" next to numbers | Cannot be checked or compared | Whole numbers, and a check that they do not fall as the level rises |
| F8 | History file | It said the track record "keeps a nought" until an advert count is done. The same commit had set it to 2 | The record contradicted the data | Corrected, with the decision of 8 December |
| F9 | `Project definition.md` | Status of 2 December. No job level, no history file, no new tables, no decisions of 8 December. A blank line cut the file table in two | The file is the project's source of truth | Brought up to date; table repaired |
| F10 | Model document | Its link to the methodology had led nowhere since the output moved to `dist` | A dead link in the main document | Link corrected. The build now checks every relative link in every markdown file it writes |
| F11 | README | It said the build stops on the first error. It lists every error | Wrong description of the tool | Corrected |
| F12 | Whole repository | The containment rule was only stated. It was broken twice | The repository is public | `tools/containment.py`, three hooks, the last step of the build. History rewritten locally |
| F13 | Spreadsheet | A different file on every build, because of a time stamp | A rebuild with no change still showed a change | Stamped with the date of the model |
| F14 | Methodology 8.2 | The list of what a role holds did not name the job level | The method did not describe its own data | One sentence added |
| F15 | Methodology 13 | The check list did not have the two new checks | The list and the build differed further | Checks 25 and 26 added |
| F16 | `market.csv` | The reading still said the model proposes 0 years for the Scrum Master | Contradicted the track record | Reworded |
| F17 | README section 5 | It points to a commit for recovering the pipeline file, where the runner's name is now a placeholder | The recovered file would not run as it is | One sentence added |

Checked after the fixes: the build passes with all 26 checks. Eight deliberate faults in the new tables each stop it with a clear message: a role with no job level, a typical level outside its range, a level that does not exist, a level that falls along the ladder, two tracks that hold the ladder, no career level, experience that falls, a gap in the levels. A trial profile that fills the management column and lowers one ceiling builds as version 2.1. A profile written for version 1 is refused.

### 6.2 Proposed

These need a decision of yours or a larger piece of work. Nothing here is changed yet.

| No. | Where | What is inconsistent | Why it matters |
|---|---|---|---|
| P1 | Track record and job level | The Scrum Master is confirmed with 2 years of experience and sits at level 3, which usually asks for 5 | The two numbers are read side by side in hiring. The history file explains the gap as three years of earlier career, but the data states only the 2 |
| P2 | Methodology 8.1 | The track record is part of the confirmation gate. Its statements are worded as conditions of entry ("two years as a Scrum Master"), and the decision of 8 December treats it as one | It is unclear when a candidate must have the years: to start, or to be confirmed |
| P3 | `role_job_levels.csv` | The Agile Coach can reach level 5 and nothing says what that takes. The other two roles with a higher ceiling say it | The range cannot be applied |
| P4 | System map | The method says every element of the model has a place on the map. The job level has none | A stated rule that the build no longer enforces for the newest element |
| P5 | Role documents | Hiring and grading is one of four uses. The role definition, the overview and the one-page comparison do not show a job level | The documents people read do not carry the new information |
| P6 | Methodology 8.5, history file | The level of each role is stated three times: in the data, in the methodology and in the history file | A change to the data leaves two stale copies |
| P7 | Methodology 13 and the build | The list of checks is kept by hand in both. They differ in order and wording, and the build has one check the methodology does not list | The same drift as P6 |
| P8 | Project record | Decisions are in three files. The history file says it does not track the model's content, and holds the reasoning for the job levels | No single place to find a decision |
| P9 | Versions | Nothing says what raises the first number. The README says a published version stays as it was; the build overwrites a version folder in place, and `1.0` changed six times on 7 December after it was first written | A document someone was graded against can change under the same number |
| P10 | README and history file | The README says: commit the inputs and the rebuilt output together. Rule 4 of the history file says: only the machine with the document font makes the PDFs. Which machine that is, is not written down | The two rules cannot both be followed from the other machine. This is how the output fell behind the data |
| P11 | README section 4 | It says the shared branch is improved from a clone of the shared repository only. Commit `907f119` shows it was written from a tailored clone | This is the root of both traces in section 3.3. A check in one clone does not protect the branch |
| P12 | Build | One script of 3,064 lines that runs from top to bottom, edited by two agents on two machines, with no automated test | Every change risks the rest. The eight fault tests above were run by hand |
| P13 | Methodology 13.1, README | Both still describe one profile and a version of two numbers. The decisions of 8 December (layers, a number per layer, layers that add tables) are only in the history file | The method does not describe what is about to be built |
| P14 | PDFs | A different file on every print and on every machine | Whether the committed PDFs are current cannot be checked |
| P15 | Job level and reach | Section 5.3 says scope corresponds to reach and that this is "the thing to check first". No check compares them | The correspondence the mapping rests on is not held by the build |
| P16 | Names | The folder `meta-model` holds the method, the model and the build. The file `Meta-model.md` is the model document, not the meta-model | "Meta-model" and "model" are used for the same things |

## 7. Proposed improvements

In order of value. Size: S is up to an hour, M is a few hours, L is a day or more.

| No. | Improvement | Why | Size | Answers |
|---|---|---|---|---|
| 1 | **Protect the public branch.** Write to it only from a clone that has no profile. Install the hooks in every clone that can push. Add a check on GitHub that runs `tools/containment.py` on every push | A leak cannot be fully undone. One unprotected clone is enough | S | P11 |
| 2 | **Settle the two experience questions** (decisions 2 and 3), then state the answer in the track record and the methodology | They are the only open contradictions in the model itself | S | P1, P2 |
| 3 | **Show the job level where people read:** a row in the one-page comparison, a short part in the role definition, a line in the overview | The model has the information and the documents do not | M | P5 |
| 4 | **Say each thing once.** Generate the list of checks and the table of role levels into the methodology from the build, as the role documents are already generated. Keep one decision log and point to it from the other files | Three copies drift. Two already had | M | P6, P7, P8 |
| 5 | **Version rules.** Write down what raises the model's number. Make a version folder final once the next version exists. Put the generated list of changes and a short written account in each version folder | A version is a promise to the people graded against it | S to M | P9 |
| 6 | **Tests and a second machine.** Keep the fault tests in the repository and run them, and the build, on both Python versions on every push. Add a mode that only checks whether the output is current | Catches a break before the other machine meets it | M | P10, P12 |
| 7 | **A declared shape for every table:** columns, types, allowed values and references in one place, checked by one routine. Then split the script into loading, checking and views | Most checks are the same check written again. New tables would be read and checked the day they are added | L | P12, F1 |
| 8 | **The same documents on every machine.** Ship one open font with the repository and use it in every page | Line breaks and page counts would stop depending on the machine, and either machine could make the PDFs | M | P10, P14 |
| 9 | **Write the design of layers into the methodology before building it:** what a layer may change, how its tables reach the documents, how the version is counted | It is the largest change ahead, and the method is silent on it | M | P13 |
| 10 | **Small completions:** a place for the job level on the system map, what level 5 takes for the Agile Coach, a table that sets reach beside job level per role | Each closes a stated rule | S | P3, P4, P15 |
| 11 | **Names.** Call the data "the model" and the method "the meta-model" everywhere, and rename the model document | Low value; do it together with improvement 7 | S | P16 |

## 8. Decisions for you

| No. | Question | Options | My recommendation |
|---|---|---|---|
| 1 | Replace the history on GitHub with the rewritten one? | Yes, by a forced push. No, keep the public history and add today's work on top | **Decided on 8 December 2026: yes, and done.** The other clone still has to be re-synced (section 3.3) |
| 2 | A Scrum Master with 2 years sits at a level that usually asks for 5. Which reading holds? | (a) The 2 years are in the role or close to it, on top of earlier work: say so in the statement. (b) The Scrum Master's range starts at level 2. (c) The level's years are a guide and no more: say so | (a). It is what the history file already argues, and it keeps the statement that there is no junior rung |
| 3 | Is the track record a condition to enter a role or to be confirmed in it? | Entry. Confirmation. Split: years to enter, hours and changes to be confirmed | Split. The years are what a candidate brings; the rest is shown in the role |
| 4 | The management title beside a professional level: leave it to a profile, or state the method's published sample? | Empty (as built). The sample: Senior Supervisor, Manager, Senior Manager, Director for levels 3 to 6 | Empty. The method itself calls it a sample, and the project already decided it belongs in a layer |
| 5 | Show the job level in the role definition, the overview and the one-page comparison? | Yes. Only in the model document | Yes, after decisions 2 and 3 |
| 6 | Give the job level a place on the system map? | Yes: on the perceived value of the role and the reach of the work. No: say in the method that the map covers capability only | Yes |
| 7 | What does level 5 take for an Agile Coach? | Proposed wording: "The clients are the leaders of a function, and the advice covers more than one department." | Review the wording |
| 8 | Is a version folder final once a newer version exists, and what raises the model's number? | Proposed: any change to a value or a table raises it; a change to layout or wording does not, and is rebuilt into the newest folder only | Accept |
| 9 | Which machine makes the PDFs? | This one. The other one. Either, once a font ships with the repository | Either, with a shipped font (improvement 8). Until then, this one |
| 10 | Should "the Scrum Master is not an entry role" be a decision check, so that no profile can set the years back to none? | Yes. No: an organisation may hire Scrum Masters without experience | No. It is a market fact of the generic model and a profile may differ |

Still waiting from earlier reviews: the open proposals in the model (levels, mandatory and elective areas, second pillar, track record, confirmation periods) and the role-side proposals (functions, services, toolkit, the people around the role).
