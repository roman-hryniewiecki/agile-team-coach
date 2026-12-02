# Role meta-model: methodology

Version 0.1 (pilot), 2 December 2026.

## 1. What this is

The meta-model is a common language for describing the four roles on the ladder (Scrum Master, Agile Team Coach, Agile Coach, Enterprise Agile Coach) and the step from each role to the next. This document says how the model is built and how it is used.

The model itself is data, held once in `meta-model/data`. Every readable view (documents, spreadsheet, diagrams) is generated from that data into `meta-model/views`, so the views cannot drift apart.

The model has four uses, and each asks something different of it.

| Use | What it needs from the model |
|---|---|
| Define and compare roles | A profile for each role and the step between neighbouring roles |
| Plan development | The gap between a person and a role, and a sensible order to close it in |
| Assess people | Level descriptions that can be observed and checked, with examples of evidence |
| Hiring and grading | Must-have levels, measurable thresholds, and a link to an outside grading reference |

**Status.** This is a draft built on research and proposals. It has not been validated for hiring or pay decisions and should not be used for them until HR has reviewed it.

## 2. Building blocks

| Block | What it is |
|---|---|
| Space | Everything a role can be described by. |
| Family | A group of dimensions that answer the same question about a role. There are five. |
| Dimension | One mostly independent part of the space, for example facilitation or number of teams served. |
| Skill | A named ability inside a capability dimension. Skill IDs come from the [Skills index](../index/Skills%20index.md). |
| Scale | The ordered levels a dimension is measured on. |
| Level description | What a level looks like in practice, written so that a second person could check it. |
| Role profile | The level a role requires on every dimension. |
| Step | The difference between two neighbouring role profiles. |
| Influence link | A statement that one element drives another. Links make up the causal loop diagram. |

```
Space
└── Family                 five of them
    └── Dimension          measured on one scale, or on depth and reach
        └── Skill          rated on the dimension's depth scale

Role profile = a level on every dimension
Step         = the next role's profile minus this role's profile
```

## 3. The space and its five families

| Family | Question it answers | Examples of dimensions | Kind of scale |
|---|---|---|---|
| Capability | What can the person do, and how well? | Facilitation, coaching, delivery and project management, change and transformation | Depth, with reach |
| Breadth | Across how many? | Agile methods mastered, kinds of teams and work, industries | Count |
| Scope | For how large a system, and for whom? | Teams served, size of organisation, seniority of the people served, level of operation | Reach |
| Accountability and impact | What does the role answer for, and what does it change? | What the role is answerable for, responsibility for other practitioners, outcomes delivered | Reach |
| Experience and track record | What has the person done, and for how long? | Months in role, coaching hours, transformations contributed to | Threshold |

A difference between two roles can therefore lie in any family: a new capability, more depth, more reach, more methods or industries, a larger scope, a wider accountability, or more experience.

### 3.1 How the families map to the workshop board

The workshop board (indexed in `research_notes/Role ladder workshop board`) proposed three axes of development and nine criteria for a role description. They are inputs to this model. The tables show where each one lands.

| Board axis | Families |
|---|---|
| Deepen the craft | Capability (depth); Breadth (methods) |
| Broaden who and what you serve | Breadth (kinds of work); Scope (level of operation); Accountability (responsibility for other practitioners) |
| Scale and altitude | Scope (teams, organisation size, seniority served); Breadth (industries) |

| Board criterion | Family |
|---|---|
| 1. Organizational awareness and knowledge and skills | Capability |
| 2. Industry knowledge and skills | Capability; Breadth (industries) |
| 3. Job knowledge and skills | Capability; Breadth (methods) |
| 4. Depth of experience | Experience and track record |
| 5. Delivered outcomes | Accountability and impact |
| 6. Responsibility for others | Accountability and impact |
| 7. Closeness, acumen, focus to business | Capability (business knowledge); Scope (level of operation) |
| 8. Impact leverage potential | Accountability and impact |
| 9. Scope of control | Scope; Accountability and impact |

Criteria 4, 5, 6, 8 and 9 had no home in the Skills index, which covers skills only. The Accountability and Experience families exist to hold them.

### 3.2 The independence test

Dimensions should be mostly independent. The test is a counter-example:

> Two candidates stay separate dimensions only if a realistic person can be high on one and low on the other.

If no such person exists, the two are merged, or one becomes a part of the other.

| Candidates | Realistic counter-example? | Result |
|---|---|---|
| Facilitation and number of teams served | Yes: an expert facilitator who works with one team | Separate dimensions |
| Facilitation and facilitation of multi-team planning | No: the second is the first applied to a larger group | Not a dimension. It becomes a reach level of facilitation |
| Coaching and coaching of senior leaders | No: the same craft with a more senior client | Not a dimension. Seniority served is a scope dimension |

The test is about definitions. Dimensions that are independent by definition still influence each other over time: skill earns credibility, credibility earns a larger scope, a larger scope builds experience. Those influences are recorded in the causal loop diagram (section 8), not in the definitions.

## 4. Taxonomies and the roll-up rule

Inside a family the model is a tree: family, dimension, skill. Every skill belongs to exactly one dimension.

Within a capability dimension a skill plays one of three parts:

| Part | Meaning |
|---|---|
| Core | The dimension cannot be at a level unless this skill is. |
| Supporting | Contributes to the dimension and may lag one level behind. |
| Reach evidence | The skill is the dimension applied at a larger reach. It is not rated for depth; it shows which reach level has been achieved. |

**The roll-up rule.** A dimension is at depth level L when every core skill is at L or above and every supporting skill is at L minus 1 or above. The dimension's level is the highest L for which this holds.

Worked example, facilitation for the Scrum Master:

| Skill | Part | Level |
|---|---|---|
| FAC-01 Designing and guiding group processes | Core | 3 |
| FAC-02 Designing and running team events and retrospectives | Core | 4 |
| FAC-03 Participatory facilitation techniques | Supporting | 3 |

Both core skills are at 3 or above, and the supporting skill is at 2 or above, so the dimension is at level 3. It is not at level 4, because FAC-01 is below 4.

The Skills index lists two more facilitation skills: facilitating multi-team planning events (FAC-04) and large-group and executive facilitation (FAC-05). Under the independence test these are facilitation at a larger reach, so they are reach evidence and are not rated for depth.

A threshold is used and not an average because an average can hide a missing core skill behind strong supporting ones.

## 5. Scales

### 5.1 Four kinds of scale

| Kind | Measures | Length | Used by |
|---|---|---|---|
| Depth | How well a person masters something | Five levels | Capability dimensions and their skills |
| Reach | The size of the situation or system | As many steps as it naturally has | Capability dimensions, as a second value; scope and accountability dimensions |
| Count | How many | As many steps as it naturally has | Breadth dimensions |
| Threshold | A measurable minimum | One value per role | Experience dimensions |

**One scale measures one thing.** A skill can grow in mastery and in the size of the situation it is used in, and these do not always move together. A capability dimension is therefore recorded as two values, depth and reach. Facilitation at depth 3 and reach "one team" is a different point from facilitation at depth 5 and reach "dozens of teams". The research found that most published models mix seniority with scale; this rule keeps them apart.

### 5.2 The depth scale

Depth has five levels. The stages come from the Dreyfus model of skill acquisition, which describes how a person works at each stage. The wording of what the person can do follows Bloom's taxonomy, which orders abilities from recalling to creating.

| Level | Name | How the person works | What the person can do | Bloom |
|---|---|---|---|---|
| 1 | Novice | Follows given rules and procedures | Names and explains the concepts; carries out a procedure when told which one | Remember, understand |
| 2 | Advanced beginner | Recognises common situations; needs help when a situation departs from the standard | Applies standard techniques in familiar situations | Apply |
| 3 | Competent | Plans the work and answers for the result | Chooses between known approaches and carries the work out independently in varied situations | Apply, analyse |
| 4 | Proficient | Reads the situation as a whole | Adapts and combines approaches to fit the situation; teaches and guides others | Analyse, evaluate |
| 5 | Expert | Acts from deep experience, including in situations no one has met before | Creates new approaches, sets the standard others follow, develops other experts | Evaluate, create |

The role documents written before this model use four labels. They map as follows.

| Four labels | What the UK Government framework says the person can do | Five levels |
|---|---|---|
| Awareness | Describe the fundamentals of the skill | 1 Novice |
| Working | Apply the skill with some support | 2 Advanced beginner |
| Practitioner | Apply the skill without support and share knowledge of it | 3 Competent |
| Expert | Lead and guide others in the skill's best practice and teach its advanced techniques | 4 Proficient or 5 Expert |

Every existing "expert" rating is reviewed when it is carried over: level 4 if the person adapts the skill and guides and teaches others, level 5 only if the person also creates new approaches and sets the standard.

The Agile Coaching Growth Wheel states that its five levels are based on the Dreyfus model, so they line up one to one: Beginner, Advanced Beginner, Practitioner, Guide and Catalyst are levels 1 to 5. Its per-level guidance is the main source for the level descriptions of the coaching skills. Two cautions apply. "Practitioner" names the third of four levels in the UK framework and the third of five in the Growth Wheel. And some Growth Wheel guidance mixes depth with scope, which this model separates.

**Level 5 is not a target.** The Growth Wheel says so of its own top level. A role profile states the minimum needed to hold the role, so most roles sit at level 3 or 4 in most dimensions, and level 5 is required only where creating new approaches is part of the role.

### 5.3 The reach scale

Reach says how large the situation is. The general scale has six steps.

| Step | Reach |
|---|---|
| R1 | One team |
| R2 | Two or three teams |
| R3 | A group of four to six teams |
| R4 | A team of teams: 7 to 20 teams, such as a programme, a release train, a tribe or a department |
| R5 | Dozens of teams: a business unit |
| R6 | The enterprise |

Each capability dimension states what reach means for it. For facilitation it is the size of the group and the event. For change and transformation it is the size of the organisation being changed.

A scale may have steps above what the top role requires. The profile of a role states the minimum needed to hold it.

### 5.4 Count and threshold scales

A count scale states what is counted and what qualifies. For agile methods, an item counts when the person holds it at depth 3 or above, and the catalogue of what counts as a method is section 4 of the Skills index.

A threshold is a measurable minimum, such as months in a role. Each threshold is marked as sourced (a published gate, such as a certification requirement) or proposed.

### 5.5 Rules for writing level descriptions

1. **One thing per scale.** A depth description does not mention size; a reach description does not mention mastery.
2. **Observable.** A description starts with a verb and says something a second person could check.
3. **Cumulative.** Each level includes the levels below it and states only what is new.
4. **Evidence.** Each level names examples of what an assessor would look at.
5. **No role names.** Levels describe capability. Roles point at levels, never the other way round.
6. **Basis.** Each description carries a basis tag (section 12).

## 6. Roles and steps

**Role profile.** A role's profile is the level it requires on every dimension. It is the minimum needed to hold the role. Each role has one profile; there are no grades inside a role.

**Emphasis.** Besides the level, the profile records how much of the role each capability takes: core, regular or occasional. Emphasis can fall from one role to the next. Levels cannot.

**Progression rule.** No level falls from left to right on the ladder. A person who moves up keeps what they could do. If a skill is used less in a higher role, its emphasis falls and its level stays.

**Step.** A step is calculated, not written: it is the next role's profile minus this role's profile. A step can contain six kinds of change.

| Kind of change | Example |
|---|---|
| A dimension is entered | A role first needs any level in a dimension |
| Depth rises | Facilitation from 3 to 4 |
| Reach rises | Facilitation from one team to a group of four to six teams |
| A count rises | Methods mastered from 1 to 3 or 4 |
| A threshold rises | Coaching hours from none to a set number |
| Emphasis changes | Change and transformation from occasional to regular |

The ladder then reads as the workshop board draws it:

```
Scrum Master + step 1 = Agile Team Coach
Agile Team Coach + step 2 = Agile Coach
Agile Coach + step 3 = Enterprise Agile Coach
```

**Reconciliation with the board.** The board states each step as a stack of additions. Every item on the board is matched to a change in the model. Every change in the model that the board does not mention is listed with its basis. Neither list may be left unexplained.

**Decisions.** Decisions already taken about a role are written as checks (for example: the Agile Team Coach's reach is a group of four to six teams). The build fails if a profile contradicts a decision.

## 7. The role-to-space map, balance and the job market

**Map.** The map is a grid of dimensions against roles. It shows where each role enters a part of the space, where it deepens and where it widens, so the growth along the ladder can be read at a glance.

**Balance.** Two measures show whether the ladder is balanced.

| Measure | How it is calculated | What is flagged |
|---|---|---|
| Size of a step | The sum of all level increases in the step, by family | A step less than half the size of the largest step |
| Load of a role | The number of capability dimensions with core emphasis, and the number required at depth 5 | A role that requires depth 5 in more than a third of its capability dimensions |

The flags are rules of thumb, proposed here, not established limits. A flag asks for a second look; it does not prove a fault.

**Job market.** Each role profile is compared with evidence of demand: the skills named in job adverts for the matching titles, the tiers of credentials on offer, and the order of pay. Each dimension is then marked as asked for, paid for, or not named by the market. The evidence collected so far is small (tens of UK adverts per title), so the marks are indications. A larger coded sample of adverts is planned for the full model.

## 8. The causal loop diagram

**Why.** The role profiles are static. The diagram shows what drives what: which capability unlocks which, and which loops make the role succeed or fail in practice.

**Variables.** The diagram's variables are the model's dimensions plus a small number of outcomes and conditions, such as team self-sufficiency, time available for coaching, credibility with managers and the number of teams per coach.

**Links.** Each link is a row in a table.

| Field | Meaning |
|---|---|
| From, to | The cause and the effect |
| Sign | Plus if the effect moves the same way as the cause, minus if it moves the opposite way |
| Strength | A range. A strength of 0.5 means a 10% change in the cause leads to about a 5% change in the effect, other things equal |
| Delay | None, short (weeks) or long (months or more) |
| Basis | Sourced or proposed |

**Loops.** A script finds every closed loop in the table. A loop is reinforcing if it has an even number of minus links and balancing if it has an odd number. The loop's gain is the product of its link strengths, calculated for the low and the high end of each range.

| Mark | Condition |
|---|---|
| Above 1 | The low end of the gain range is above 1: the loop amplifies itself |
| Possibly above 1 | Only the high end is above 1 |
| Below 1 | The loop dies away unless something keeps feeding it |

**Leverage points.** A leverage point is a variable that sits on the most reinforcing loops and that someone can act on. The script ranks them.

**Limits.** No measured data exists for the strengths. They are estimates, which is why they are given as ranges and why the marks are cautious. The diagram is for ranking and for directing attention. Where the role's measures of success later produce data, estimates should be replaced with it.

## 9. Using the model

### 9.1 Define and compare roles

Read a role's profile for what the role requires. Read a step for what separates two roles. The ladder view shows the steps side by side with the workshop board.

### 9.2 Plan development

1. Record the person's current level on each dimension (section 9.3).
2. Subtract it from the target role's profile. What remains is the gap.
3. Order the gap. First close anything a later item depends on. Then prefer items that sit on reinforcing loops in the diagram, because gains there feed further gains.

### 9.3 Assess people

1. The person rates themselves against the level descriptions and names the evidence for each rating.
2. A second rater, such as a manager or a senior coach, rates independently from the same evidence.
3. Differences of more than one level are discussed against the descriptions until they are resolved.

A level is met when its description is true of the person most of the time and evidence exists for it. Having done something once under guidance does not meet a level.

### 9.4 Hiring and grading

- **Must-have.** Dimensions with core emphasis at the role's required level, plus the thresholds, are the must-haves. Other dimensions can be developed in the role.
- **Outside reference.** The levels of responsibility in SFIA (autonomy, influence, complexity, knowledge, business skills) are used as an outside check on where a role sits against other professions.
- **Caution.** Thresholds marked "proposed" are starting points for discussion with HR, not tested requirements.

## 10. How the full model is built

| Stage | Work | Check before moving on |
|---|---|---|
| 1. Dimensions | Apply the independence test to the 15 areas of the Skills index and to the candidates for breadth, scope, accountability and experience. Expect about 25 dimensions. | Every candidate is kept, merged or made a reach level, with a reason |
| 2. Taxonomy | Sort the 95 skills into dimensions and mark each as core, supporting or reach evidence. | Every skill is in exactly one dimension |
| 3. Scales | Choose the scale for each dimension and write its level descriptions from the sources. | Every level has a description, evidence examples and a basis |
| 4. Role profiles | Set skill levels and dimension levels for the four roles and apply the roll-up rule. | No level falls from left to right; roll-up is consistent |
| 5. Steps | Calculate the steps, reconcile them with the board and run the decision checks. | No board item and no model change is unexplained |
| 6. Balance and market | Calculate the balance measures and mark each dimension against market evidence. | Every flag is either acted on or explained |
| 7. Causal loop diagram | List variables and links, find the loops, rank the leverage points. | Every link has a basis |
| 8. Review | Review with the project owner and record the version. | Review notes are answered |

The pilot runs all eight stages on three items (facilitation, change and transformation, agile methods mastered) to test the method before the full build.

## 11. Data layout and checks

| File in `meta-model/data` | Holds |
|---|---|
| `families.csv` | The five families |
| `dimensions.csv` | Dimensions, their family and their scales |
| `skills.csv` | Skills, their dimension and their part (core, supporting, reach evidence) |
| `scales.csv`, `scale_levels.csv` | The scales and the general meaning of each level |
| `dimension_levels.csv` | The level descriptions for each dimension, with evidence examples and basis |
| `roles.csv` | The four roles in ladder order |
| `role_levels.csv` | Each role's level and emphasis on each dimension |
| `skill_levels.csv` | Each role's level on each skill |
| `board_ladder.csv` | The workshop board's step items and what each maps to |
| `assertions.csv` | Decisions written as checks |
| `cld_variables.csv`, `cld_links.csv` | The causal loop diagram |

To check the data and regenerate every view:

```
python meta-model/build/build.py
```

The build stops with an error if any of these checks fails:

1. Every ID is unique and every reference points to something that exists.
2. Every dimension has a scale, and every level of every scale used has a description.
3. No role level falls from left to right.
4. Each capability dimension's depth agrees with its skills under the roll-up rule.
5. Every board item is mapped to a model change or marked as outside the current scope.
6. Every assertion holds.

## 12. Basis tags and changes

Every level description, role level and link carries one basis tag.

| Tag | Meaning |
|---|---|
| sourced | Taken from a published source, which is named |
| board | Taken from the workshop board |
| decided | Decided by the project owner |
| derived | Carried over from the Skills index baseline |
| proposed | Proposed in this project and not yet confirmed |

To change the model, edit the data files and run the build. The spreadsheet and the other views are generated and are overwritten on every build.

## 13. What the pilot showed

The pilot ran all eight stages on three dimensions: facilitation, change and transformation, and agile methods mastered. Its results are in [views/Meta-model pilot.md](views/Meta-model%20pilot.md).

1. **Some skills in the index are reach, not skill.** Facilitating multi-team planning and large-group facilitation turned out to be facilitation at a larger reach. More of these are likely in other areas, for example coaching of senior leaders. The full model will therefore have fewer than 95 skills rated for depth.
2. **Level 5 is rarely required.** Once the facilitation levels were written from the Growth Wheel's wording, the Agile Coach and the Enterprise Agile Coach needed depth 4, not 5. After the Agile Team Coach, facilitation grows in reach only. This matches the workshop board, which adds no facilitation after step 1.
3. **The model and the board differ in three places.** The model raises facilitation reach at steps 2 and 3, and methods mastered at step 2. The board is silent on all three. The ladder view marks them.
4. **Step sizes cannot be judged yet.** The three steps measure 8, 5 and 4 level increases. With three of about 25 dimensions this shows that the measure works, not how the real ladder is balanced.
5. **Three loops may amplify themselves.** They are the span spiral, the same spiral by way of meeting administration, and the self-sufficiency loop. The variables with most leverage are where the coach spends its time, the number of teams per coach and the administrative load. This supports the decisions already taken: intensive work with about two teams at a time, and routine events run by team members.

### Questions for the review

1. Is it workable to record depth and reach as two values, or should each capability have one combined scale?
2. Are the six reach steps the right ones, and should every capability use the same steps?
3. Should any role be required at level 5, and in which dimensions?
4. For the three changes the board does not mention: keep the model's reading, or follow the board?
5. Are the steps for methods mastered (1; 2; 3 to 4; 5 to 7; all in common use) the right ones?
6. The link strengths in the causal loop diagram are estimates made in this project. Who should review them?
