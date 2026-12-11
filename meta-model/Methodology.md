# Role meta-model: methodology

Version 0.8 of the method, 11 December 2026. Version 0.3 added the entry profile and the full profile of a role (section 8.3). Version 0.4 adds the track record (section 8.1), the market comparison from the coded advert sample (section 9) and the check that every element of the model has a place on the system map (section 11). Version 0.5 added the second part of the role side (functions, services, toolkit and the people around the role, section 8.2) and the role documents generated from the model (section 14). Version 0.6 added profiles, which adjust the model for one organisation, and the two-part version of a build (section 13.1). Version 0.7 adds the job level, a second scale that describes the job and not the person (sections 4.5, 5.3 and 8.5), with the two checks that hold it together (section 13). Version 0.8 splits the track record across the two gates (section 8.1), gives the job level a place on the system map (section 11), and writes down what raises a version and when a version folder is closed (section 13.1). The full model covers all 14 capability areas in a first draft; it is in [dist/generic/3.0/views/Meta-model.md](../dist/generic/3.0/views/Meta-model.md).

## 1. What this is

The meta-model is a common language for describing the four roles on the ladder (Scrum Master, Agile Team Coach, Agile Coach, Enterprise Agile Coach) and the step from each role to the next. This document says how the model is built and how it is used.

The model itself is data, held once in `meta-model/data`. Every readable view (documents, spreadsheet, diagrams) is generated from that data into `dist/generic/<version>`, so the views cannot drift apart. A profile in `profiles/NAME` adjusts values of that data for one organisation and is built to `dist/NAME/<version>` beside it; `README.md` describes how.

The model has four uses.

| Use | What it needs from the model |
|---|---|
| Define and compare roles | A profile for each role and the step between neighbouring roles |
| Plan development | The gap between a person and a role, and a sensible order to close it in |
| Assess people | Statements that can be observed and checked, with examples of evidence |
| Hiring and grading | What is needed to enter a role, what confirms it, and an outside grading reference |

**Status.** This is a draft built on research and proposals. It has not been validated for hiring or pay decisions and should not be used for them until HR has reviewed it.

**Inputs.** The workshop board, the role brief, the Skills index and the research are inputs. They were not written to be free of overlap. The structure below is designed here, and section 2.3 shows where every input item lands.

## 2. Kinds of thing

### 2.1 Six kinds

Before anything is sorted by subject, it is sorted by what kind of thing it is. Every item in the model is exactly one of six kinds.

| Kind | What it is | Example |
|---|---|---|
| Role | A designed position: its purpose, what it answers for, the reach it is given, the profile it requires | Agile Team Coach |
| Person | A practitioner: capabilities, a second pillar, a track record | A coach being assessed |
| Capability | Something that can be done, organised as area and skill | Facilitation |
| Situation | Where the work happens: its reach, the kind of work, the seniority of the people involved | Planning for six teams |
| Performance | A person applying a capability in a situation: observed behaviour and its output | Led the event; plans produced |
| Outcome | What changed for the teams, their managers or the organisation | Teams deliver to plan |

A role is on the demand side: it asks for outcomes at a certain reach. A person is on the supply side: they bring capabilities and a record of performance. The model compares the two.

### 2.2 Six relations

| Relation | Between | Meaning |
|---|---|---|
| Is part of | Skill and area | The parts add up to the whole (section 7) |
| Enables | Capability and performance | Without the first, the second cannot be sustained (section 5) |
| Produces | Performance and outcome | The work leads to the result |
| Requires | Role and profile | What a role asks of a person (section 8) |
| Plus a step | Role and next role | A role is the role before it plus a step (section 8) |
| Influences | Any two variables | One moves the other over time (section 11) |

### 2.3 Sorting the inputs

Every item of input is given one class and one place in the model. The class is one of the six kinds; or "relation", when the item states a link between things; or "method", when the item is about how to build the model. An item that says two things at once is split first. The view `Input mapping` lists every item on the workshop board, in the role brief and in the repository description with its class and where it landed.

Two things that earlier drafts treated as dimensions turn out to be derived from other items and are no longer dimensions:

- **Methods mastered** is a count over capability: the number of methods a person holds at level 3 or above.
- **Experience** is the record of past performance: what was done, at what reach, with what result.

## 3. Capability: areas, skills and the work cycle

A capability area, such as facilitation, is made of skills. The skills are arranged along the cycle the work runs through.

### 3.1 The work cycle

| Phase | What happens | What it leaves behind |
|---|---|---|
| See | Recognise the problem, including when nobody has asked | A stated problem |
| Define | Lead the client to a clear purpose | An agreed purpose or goal |
| Design | Work out how the purpose will be met | A design |
| Lead | Lead the people through the work | Work carried out with the people involved |
| Implement | Put the result in place and make it last | The outcome, in use |

Not every capability has all five phases. A shorter cycle merges neighbours. Facilitation has three: define the session's goal, design the workshop, lead it to outcomes. Change and transformation has all five.

### 3.2 Why the cycle matters

- **It gives every area the same inner structure**, so skills in different areas can be compared.
- **It gives each phase an output**, which is something that can be observed.
- **It tells levels apart.** The more of the cycle a person owns, the higher the level (section 4.2).

## 4. Levels

### 4.1 A level is three linked statements

| Statement | Says | Known from |
|---|---|---|
| Skill | What the person can do | Demonstration, test, credential |
| Behaviour | What the person is seen doing, and at what reach | Observation, records |
| Outcome | What it achieves | Results |

Skill enables behaviour, and behaviour at a given reach produces the outcome. The three statements describe the same level from three sides.

The outcome statement keeps two kinds of result apart. The coach's **own outputs**, such as a session that reached its agreed outcome, show skill. **Results in the teams**, such as teams that keep improving without the coach, show impact, and the credit for them is shared with the teams and their managers.

### 4.2 Levels 1 to 4

The stages follow the Dreyfus model of skill acquisition. The wording of what a person can do follows Bloom's taxonomy.

| Level | Name | How much of the cycle the person owns | How the person works |
|---|---|---|---|
| 1 | Novice | None. Carries out a given design with guidance | Follows given rules. Can explain the concepts |
| 2 | Advanced beginner | Lead. Leads a standard design in a familiar situation | Recognises common situations. Needs help when things leave the standard |
| 3 | Competent | Define, design, lead and implement, without support | Chooses between known approaches and answers for the result |
| 4 | Proficient | The whole cycle, including seeing the problem unprompted | Reads the situation as a whole, adapts the approach to it, guides others |

Every role on the ladder can be held at level 4 or below.

### 4.3 Level 5 is a distinction

Level 5 is not a higher level of one skill. It describes a whole person: the craft at level 4, plus a second pillar at its highest level (section 6). It marks an expert enterprise coach who is also, for example, a seasoned organisational leader. No role requires it.

A consequence: level 5 cannot be reached through coaching practice alone. The path runs through leadership, a domain, an organisation or science.

### 4.4 How this lines up with other scales

| This model | UK Government framework (four labels) | Agile Coaching Growth Wheel |
|---|---|---|
| 1 Novice | Awareness: describe the fundamentals | Beginner |
| 2 Advanced beginner | Working: apply with some support | Advanced Beginner |
| 3 Competent | Practitioner: apply without support, share knowledge | Practitioner |
| 4 Proficient | Expert: lead and guide others, teach advanced techniques | Guide |
| 5 Distinction | No equivalent | Catalyst, in part |

The role documents written before this model use the four labels. The Growth Wheel says its levels are based on the Dreyfus model, and its per-level guidance is the main source for the skill statements of the coaching areas. Its Catalyst level describes creating new approaches for the community; level 5 here asks for a second pillar as well.

### 4.5 Depth of skill and job level are two scales

The levels above describe a **person's command of one capability**. They say nothing about the job that person holds. A job architecture answers the other question — what the work is worth to an employer — and the model carries both, because its uses include hiring and grading and neither can be done with only one.

| | Describes | Scale | Set by |
|---|---|---|---|
| Depth of skill | A person, in one capability | 1 to 5, Dreyfus | Demonstration |
| Job level | A job, whatever the person in it | The professional track, 1 to 6 | The work the job is given |

Neither is derived from the other and they must never be merged. A proficient coach can hold a modest job; a demanding job can be held by someone still growing into it. They correlate, which is why the mapping in section 8.5 is possible at all, and they diverge often enough that collapsing them would make both useless.

**A note on notation.** `P1` and `P2` already mean pillar levels in this document, so professional levels are always written out: "professional level 3". In the data a job level is a track and a number in two columns, `PROF` and `3`, and never a letter joined to a number.

## 5. Reach, and how skill enables it

### 5.1 The reach scale

Reach is a property of the situation: how large it is.

| Step | Reach |
|---|---|
| R1 | One team |
| R2 | Two or three teams |
| R3 | A group of four to six teams, each of which the coach works with directly |
| R4 | A team of teams, such as a programme, a release train, a tribe or a department: usually from five to eight teams up to about 20 |
| R5 | Dozens of teams: a business unit |
| R6 | The enterprise |

**The counts are typical, and the kind of system decides.** In practice the team counts of neighbouring steps overlap: five or six teams can be a group or a small team of teams. The step is therefore set by how the work is done. At R3 the coach works with each team directly. At R4 the teams plan and deliver as one unit, and the coach works with that unit and partly through its own practitioners and managers.

**Why four to six teams for R3.** It is more teams than a Scrum Master realistically serves, which is up to three, and fewer than a normal Agile Coach engagement, which is five to eight teams and upward.

Each capability area states what reach means for it. For facilitation it is the size of the group and the event. For change and transformation it is the size of the organisation being changed.

### 5.2 Skill enables reach

Skill and reach are not independent. An expert can work with one team, but nobody sustains a large reach on a low level of skill. The relation is one-way, and the model records it in two ways.

**A minimum level for each reach step.** Each area states the lowest skill level that can sustain each reach step. A role profile that pairs a reach with a level below that minimum is rejected by the build.

**Skills that exist only from a reach step upward.** A larger reach does not only need the same skills at a higher level. It brings in skills that have no meaning at a smaller reach, such as leading a crew of facilitators. Each such skill names the reach step from which it applies.

### 5.3 Scope, complexity and impact

A job architecture orders jobs on a small number of criteria. The published description of the method used here (section 8.5) names five: knowledge, complexity, impact, autonomy and scope. This model describes a job level on three of them: scope, complexity and impact. They are close to one-for-one with what the model already holds, which is why a mapping between the two is possible rather than forced:

| Dimension | Asks | What the model already has |
|---|---|---|
| Scope | How far the job reaches, and over what | The reach scale, section 5.1 |
| Complexity | How hard the problems are, and how much judgement they need | Depth of skill, section 4.2 |
| Impact | What the job changes, and how lastingly | The outcome statement of a level, section 4.1 |

The other two criteria are already in the model and are not repeated in the job level: knowledge is the subject of the capability areas (section 3), and autonomy is how much of the work cycle a skill level owns (section 4.2).

The correspondence is the thing to check first if either scale is ever changed. It also marks the boundary: those three describe the **work**, while competencies describe the behaviour through which it is carried out. This model's levels do both, which is why its triplet maps onto three dimensions rather than one.

The three dimensions do not rise together at the same rate for every profession, and the divergence is informative. Section 8.5 measures it for this ladder.

## 6. The second pillar

A coach's craft is one pillar. A second pillar is standing that comes from outside the craft. It is what lets a coach be heard at the top of the reach scale: senior leaders listen to someone who has carried what they carry, or who knows their field or their organisation deeply.

| Pillar | What it is |
|---|---|
| Leadership standing | Having held responsibility for people and results as a manager or leader |
| Domain or industry mastery | Deep knowledge of the business or its field, such as software or product |
| Deep knowledge of one organisation | Knowing how this organisation really works, from long experience inside it |
| Scholarship in organisation science | Formal study and research in how organisations work |
| Technical mastery | Deep engineering or architecture expertise |

One pillar is enough. A pillar has four levels, P1 to P4, described in the data.

The second pillar is needed in proportion at every rung, and at level 5 it is at P4. The role brief already asks one of the Agile Team Coach: depth in its own business area.

## 7. Requirements and roll-up

A requirement takes one of three forms.

| Form | Meaning | Example |
|---|---|---|
| All of | Every listed item is needed at the stated level | The core skills of an area |
| Threshold | The item may lag one level behind | The supporting skills of an area |
| At least k of n | A choice from a list | One second pillar out of five; two further methods of the coach's choice |

**Roll-up.** An area is at level L when every core skill is at L or above and every supporting skill is at L minus 1 or above. Only the skills that apply at the role's reach are counted. A threshold is used and not an average, because an average can hide a missing core skill behind strong supporting ones.

**A skill can have a cap.** A capped skill is never required above its cap, and it does not hold its area back above the cap. Teaching is capped at level 3: a business setting needs basic to intermediate teaching, and more than that belongs to a professional trainer. Mentoring and coaching other practitioners are not capped.

## 8. Roles and steps

### 8.1 A role has two gates

| Gate | What it takes |
|---|---|
| Entry | Demonstrated skills at the levels the role requires, and the time in practice the role asks for |
| Confirmation | Observed behaviour and outcomes at the role's reach, within an agreed period |

Both gates look at the track record: the record of past performance. It has four items, and they are split between the gates.

| Item | Gate | Why there |
|---|---|---|
| Time in practice | Entry | It is what a candidate brings to the role. It can be read before the role starts |
| Coaching hours | Confirmation | |
| Breadth of settings | Confirmation | What the role is given a chance to show. None of it can be demanded of someone who has not yet held the role |
| Changes taken part in or led | Confirmation | |

The thresholds are proposals; where a published credential asks for something comparable, it is named next to the threshold. Experience is not a capability of its own. It is evidence that the capability has been used.

The years are counted as time in the role or close to it, on top of a working career that came before. This is what reconciles a figure of two years for the Scrum Master with a job level the method describes as reached after about five: the role is entered mid-career, by people requalifying into it. An employer that counts the years differently says so in its own profile.

A person who has passed the first gate and not yet the second is ready but not yet proven. This is how the model handles someone who has the skills for the next role and has not yet had the chance to show them at that scale.

### 8.2 What a role profile holds

For each capability area: the level required to enter, the reach at which it must be confirmed, the outcomes that confirm it, and the emphasis (core, regular or occasional). Besides the areas: the second pillar and any choice requirements, such as methods.

A role also has a role side, which is not about capability. It has two parts.

The first part is five statements: the role's purpose, who it serves, what it answers for, the level of the organisation it operates at, and who it reports to.

The second part describes the work and its surroundings:

| Element | What it is | Rule |
|---|---|---|
| Function | A named piece of work that a role on the ladder does. It is defined once, for the whole ladder, and draws on one or more capability areas | Every role has a stated part in every function: it performs it, contributes to it, or has no part in it. At least one role performs each function. Every capability area is drawn on by a function, and every area that is mandatory for a role is drawn on by a function the role has a part in |
| Service | Something a team or a manager can ask the role for | A service belongs to one function, and the role must have a part in that function |
| Toolkit | The techniques and instruments the role works with. They are examples, and none is required | Each item belongs to one capability area |
| Surroundings | The people around the role, the relationship with each (client, partner, sponsor, source of inputs, peer), what the role gives them and what it needs from them | A role has at least one client and exactly one sponsor, the party it reports to |

The functions also state what a role does not do: a function in which the role has no part, with the reason and the role that performs it. Services, toolkit and surroundings are written for the Agile Team Coach; the functions cover all four roles.

Last, a role has a job level: where the job sits in an employer's job structure (section 8.5). It is stated for the role and is not worked out from the profile, and nothing in the profile is worked out from it.

A profile states the minimum needed to hold the role.

### 8.3 Entry profile and full profile

A role is not entered in full. Each role has two profiles, and the way from the first to the second is the development inside the role.

| Profile | What it holds |
|---|---|
| Entry profile | What a person needs to start in the role |
| Full profile | What the role asks for once it is fully held |

Each capability area is marked for each role as mandatory or elective.

| Mark | On entry | Inside the role |
|---|---|---|
| Mandatory | Needed in full | Nothing left to raise |
| Elective | A share of the elective areas is needed in full: half of them, rounded down, and at least one. The person and the organisation choose which, to fit the local situation | The other elective areas start at the level of the role before and are raised to the full profile |

The same idea applies to methods: fewer further methods are asked on entry than the full profile holds. The second pillar is needed on entry.

Three consequences follow.

- The mandatory areas are what makes the role the same role everywhere. The core of agile coaching is always mandatory.
- The choice of electives lets a role be fitted to the local need. Two people in the same role can start from different strengths.
- A person in a role has a path to follow before the next step: from the entry profile to the full profile.

A step to the next role is still calculated from full profile to full profile. The share and the rounding are set in `rules.csv`.

### 8.4 The ladder

**No level falls from left to right.** A person who moves up keeps what they could do. If a skill is used less in a higher role, its emphasis falls and its level stays.

**A step is calculated, not written.** It is the next role's profile minus this one's.

| Kind of change in a step | Example |
|---|---|
| The entry level of an area rises | Facilitation from 3 to 4 |
| The reach rises | From one team to a group of four to six teams |
| Skills are added that exist only at the larger reach | Designing multi-team events |
| The second pillar rises | From P1 to P2 |
| A choice requirement rises | From no further methods to two |
| Emphasis changes | Change and transformation from occasional to regular |

```
Scrum Master + step 1 = Agile Team Coach
Agile Team Coach + step 2 = Agile Coach
Agile Coach + step 3 = Enterprise Agile Coach
Enterprise Agile Coach + a second pillar at its highest level = level 5, a distinction
```

A step is made in two moves: first acquire the skills, then show them at the larger reach.

**A step is not a promotion.** Position on the ladder and job level are two axes. They rise together loosely and not in step, and the model carries them separately: `roles.csv` orders the ladder, `role_job_levels.csv` grades it. A step that adds a great deal of job content may add no grade at all — which is the case for the first step, and is the subject of section 8.5.

**Reconciliation with the board.** The workshop board states each step as a stack of additions. Every item on the board is matched to a change in the model. Every change in the model that the board does not mention is listed with its basis.

**Decisions.** Decisions already taken about a role are written as checks. The build fails if a profile contradicts one.

### 8.5 Where the roles sit in a job architecture

The job architecture used here is the Radford (Aon) global job leveling methodology, chosen because a large part of this industry already grades against it, which is what makes a role definition usable for hiring and pay rather than only for development. Its structure is taken; its wording is not.

| Element | In the generic model | Why |
|---|---|---|
| The three core career tracks: support, professional, management | Taken, described in this model's words | Published |
| The six levels of the professional track and their names: Entry, Developing, Career, Advanced, Expert, Principal | Taken | Published |
| What a job at each level looks like | This model's own wording, on scope, complexity and impact (section 5.3). Proposed | The method's level descriptions are not public |
| Years of experience at each level | The pattern most often published. Proposed | The method does not publish them, and employers differ |
| Which management title a professional level is comparable to | Not stated. The column `comparable_management` is empty and is filled by a profile | The method shows the tracks side by side only as a sample; each employer sets the pairing |
| Grades, pay ranges, job titles, the letters used for levels | Not in the model | Each employer sets them |

The published sources, and what each of them shows, are in `research_notes/Meta-model sources/job_leveling_sources.md`. The method also has an executive track above the three core tracks and, in its current form, a seventh professional level. No role on the ladder reaches either, so the model leaves them out.

The four roles are mapped onto the professional track. Every value here is **proposed** and awaits review.

| Role | Typical | Range |
|---|---|---|
| Scrum Master | 3 | 3 to 4 |
| Agile Team Coach | 4 | 3 to 4 |
| Agile Coach | 4 | 4 to 5 |
| Enterprise Agile Coach | 5 | 5 to 6 |

Four things follow, and they are the reason the mapping is worth having.

**The ladder is an individual-contributor ladder.** All four roles sit on the professional track. The other tracks are management and support, so the step out of the fourth role is a change of track and not a fifth rung. Levels across tracks are grouped into shared grades where the market prices them alike, so the upper roles can be held either as a professional or as a manager at the same grade — the same grade bought two ways, one by advising and one by owning. Which track a position sits on follows the job, specifically whether it carries hiring, pay and performance. It never follows the person in it.

**Professional level 3 is the career level.** The method names it Career: the fully qualified professional, who works independently. Many employers treat it as a level at which a whole career can be spent, and the model reads it that way; the method itself does not say that progression stops there. It is where the ordinary Scrum Master sits. A competent Scrum Master therefore already stands at a level where a career can be complete, and everything above, the Agile Team Coach included, is elective. There is no level below it for this work, because the profession is not entered at the start of a career: people requalify into it carrying experience from somewhere else.

**The ladder is not a ladder of levels.** Four roles occupy three levels. A senior Scrum Master and a fully performing Agile Team Coach sit on the same one, which is the market's Senior Scrum Master title stated as a grade rather than argued about: it is the Agile Team Coach's job under another name. What separates the two is the job — any agile method rather than Scrum, four to six teams rather than one, the teams' managers among the clients — so the first step is largely lateral. The model's claim that it is the largest step stands, but it means the largest change in the content of the job, not the largest rise in seniority. The difference has to be legible in which skills each role needs, or the model cannot tell them apart at all.

**Reach grows about two and a half times faster than grade.** Across the ladder reach runs from one team to dozens, five steps, while the job level runs from 3 to 5, two. The cause is not an accident of this ladder. A job architecture prices resource ownership and decision rights; this family declines both by design. It is **advisory at every level**, and what changes as it climbs is who is advised and about what, not what it is accountable for. So it buys its levels with the altitude of its clients rather than with span of control, and altitude is cheaper. The compression also explains the title chaos the project started from: when four genuinely different jobs are squeezed into three grades, titles end up doing the work the grades are not doing.

That last point sets the ceiling. Purely advisory work runs out at professional level 5. Level 6 asks for accountability the family declines, so it is reached only where the role stops advising a function and starts leading one — a head of agile delivery, which is a different job rather than a further rung of this one. The generic model allows 6 and records the condition; an organisation with no such position caps itself lower in its own profile. The cap is deliberately not generic: the containment rule catches an organisation's name, not its shape, and a ceiling borrowed from one employer would be its shape.

**Experience.** A job architecture counts a whole career; this model's track record counts years in the role before. The two are not the same count and must not be read as one. The years that `job_levels.csv` states for each level are the pattern most often published for the method. They are a proposal, and a profile replaces them with the employer's own. The model states the market standard for the first role and leaves to a profile the question of whether those years are general delivery experience or time already spent in the role, because the answer differs by employer and the model has no basis to settle it.

## 9. The role-to-space map, balance and the job market

**Map.** The map is a grid of areas against roles. For each role and area it shows what the person can do, what they are seen doing and at what reach, and what it achieves.

**Balance.** The size of a step is the sum of its level, reach, pillar and choice increases plus the number of skills added. It is shown in three parts: the skill needed to enter (the mandatory areas, the chosen electives, the second pillar and the methods asked on entry), the reach confirmed in the role, and what is raised inside the role (the remaining electives and methods). The first part is a range, because it depends on which electives are chosen. A step less than half the size of the largest is flagged. The flag is a rule of thumb and asks for a second look; it does not prove a fault.

**Job market.** The model is compared with a sample of job adverts collected and coded in this project (`research_notes/Job advert sample`). For each capability area the build calculates the share of adverts that name it, for each of four titles: Scrum Master, Agile Delivery Lead, Agile Coach and Enterprise Agile Coach. It then names the pattern along the ladder and says whether the model agrees.

| Pattern in the adverts | The model agrees when |
|---|---|
| Asked for at every title (at least half of each title's adverts) | Every role has the area |
| Rises along the ladder (20 points or more from Scrum Master to Enterprise Agile Coach) | The level or the emphasis rises |
| Falls along the ladder (20 points or more) | The level stays and the emphasis falls |
| Rarely named (under 40% at every title) | Not judged: the area comes from the published frameworks, not from adverts |

A difference is a prompt to look again, not a fault. Adverts show what employers mention, which is less than what a role needs. The market has no adverts for the Agile Team Coach, so the comparison checks the ladder around it. Pay is not compared.

## 10. Using the model

### 10.1 Define and compare roles

Read a role's profile for what the role requires. Read a step for what separates two roles.

### 10.2 Plan development

1. Record the person's current level in each area, their second pillar and the reach they have shown.
2. Subtract from the target role's profile. What remains is the gap.
3. Close the skill gap first, since skill enables reach. Then arrange the opportunity to show it at the larger reach.

### 10.3 Assess people

The three statements give three kinds of evidence, in rising strength: the person can explain or demonstrate it (skill), the person has been seen doing it at a stated reach (behaviour), and it had the result (outcome).

1. The person rates themselves and names the evidence.
2. A second rater, such as a manager or a senior coach, rates independently from the same evidence.
3. Differences of more than one level are discussed against the statements until they are resolved.

A level is met when its statements are true of the person most of the time. Having done something once with guidance does not meet a level.

### 10.4 Hiring and grading

- **To enter a role:** the skills at the required levels, the second pillar, and the choice requirements.
- **To be confirmed in it:** the behaviour and outcomes at the role's reach.
- **Grade:** the job level each role maps to, section 8.5, which is what makes the model usable in a pay and promotion structure rather than only in a development conversation. The level is a property of the job; what a candidate brings to it is the skills and the track record above.
- **Outside reference:** the levels of responsibility in SFIA (autonomy, influence, complexity, knowledge, business skills) serve as an outside check on where a role sits against other professions. The job-level mapping is the second such check, and the two answer different questions: SFIA compares the work, a job architecture compares what employers pay for it.

## 11. The system map

**Purpose.** The system map is a thinking aid. It shows how the elements of the model play together, to support systems thinking about the role. It is not a model for scientific testing.

**Coverage.** The map covers the whole model at concept level: about twenty variables, sorted by the six kinds.

**Links.** Each link has a type, a direction and a strength.

| Field | Values |
|---|---|
| Type | *Enables*: the first makes the second possible. *Influences*: the first moves the second |
| Sign | Plus if the second moves the same way as the first, minus if it moves the opposite way |
| Strength | Strong, moderate or weak |
| Delay | Marked when the effect takes months or longer |

Directions and strengths rest on common sense and on views that are widely shared among practitioners and in the research collected. They are judgements, not measurements.

**Loops.** A script finds the closed loops. A loop with an even number of minus links reinforces itself; a loop with an odd number balances.

| Mark | Rule of thumb |
|---|---|
| Self-amplifying | Every link in a reinforcing loop is strong. The loop can feed itself, in either direction. This stands in for a reinforcement factor above 1 |
| Amplifying | A reinforcing loop with no weak link |
| Mild | A reinforcing loop with at least one weak link |
| Brake | A balancing loop |

**Leverage points.** A leverage point is a variable that someone can act on and that sits on the loops that matter most. Each one is listed with the reason and with who can act on it.

**Coverage.** The map covers the whole model at concept level. Each capability area and each other element of the model (the methods requirement, the second pillar, reach, the track record, the role side, the entry and full profile, the job level) is placed on one or more variables. The build checks that every element has a place and that a path of links joins the variables it names.

## 12. How the full model is built

| Stage | Work | Check before moving on |
|---|---|---|
| 1. Sort the inputs | Give every input item a kind and a place | Every item has exactly one of each |
| 2. Areas and cycles | Fix the capability areas and the phases each one has | Every area has a cycle |
| 3. Skills | Place each skill in one area and one phase; mark it core or supporting; name the reach from which it applies | Every skill is in exactly one place |
| 4. Levels | Write the three statements for levels 1 to 4 of each area | No statement is missing; each has a basis |
| 5. Reach | State what reach means for each area and the minimum level for each step | Every step has a minimum |
| 6. Roles | Set the two gates, the second pillar and the choice requirements for the four roles | No role needs level 5; no reach is beyond its skill; nothing falls from left to right |
| 7. Steps | Calculate the steps, reconcile them with the board, run the decision checks | Nothing is unexplained |
| 8. Balance and market | Calculate step sizes; mark each area against market evidence | Every flag is acted on or explained |
| 9. System map | List variables and links, find the loops, name the leverage points | Every link has a reason |
| 10. Review | Review with the project owner and record the version | Review notes are answered |

The pilot ran all ten stages on two capability areas (facilitation, change and transformation), the second pillar and the methods requirement. The full model then ran them on all 14 areas, in four batches with a review after each.

## 13. Data layout and checks

| File in `meta-model/data` | Holds |
|---|---|
| `kinds.csv`, `relations.csv` | The six kinds and the six relations |
| `input_mapping.csv` | Every input item with its kind and its place |
| `index_skills.csv` | Where each of the 95 skills of the Skills index lands: in an area, as a reach step, or in a pillar |
| `role_attributes.csv`, `role_side.csv` | The role side of each role: its five statements |
| `functions.csv`, `role_functions.csv` | The functions of the ladder, and each role's part in each |
| `services.csv`, `toolkit.csv`, `environment.csv` | The services, the toolkit and the surroundings of a role |
| `phases.csv` | The work cycle |
| `areas.csv`, `area_phases.csv` | Capability areas and the phases each one has |
| `skills.csv` | Skills, with area, phase, core or supporting, the reach from which they apply, and a cap where there is one |
| `levels.csv` | The general meaning of levels 1 to 5 |
| `area_levels.csv` | The three statements for each level of each area |
| `reach.csv`, `area_reach.csv` | The reach steps, what they mean in each area, and the minimum level for each |
| `pillars.csv`, `pillar_levels.csv` | The second pillars and their levels |
| `distinction.csv` | What level 5 requires |
| `roles.csv` | The four roles in ladder order |
| `role_profiles.csv`, `skill_levels.csv` | Each role's full-profile level, confirmation reach and emphasis per area, and whether the area is mandatory or elective; its level per skill |
| `rules.csv` | The share of elective areas needed on entry |
| `role_outcomes.csv` | The outcomes that confirm each role in each area |
| `role_choices.csv` | Each role's second pillar and other choice requirements, with the number asked on entry |
| `role_track.csv` | Each role's track record for the confirmation gate |
| `job_tracks.csv`, `job_levels.csv` | The three career tracks, and the professional track's six levels: name, scope, complexity and impact, the usual years of experience, and which level is the career level. The column for the management title a level is comparable to is empty in the generic model; a profile fills it |
| `role_job_levels.csv` | Each role's typical job level and the range it is seen at, whether it is advisory or accountable, and the condition for reaching the top of its range |
| `board_ladder.csv` | The workshop board's step items and what each maps to |
| `assertions.csv` | Decisions written as checks |
| `market.csv` | Further signals read from the advert sample, each with its reading. The shares per area are calculated from `research_notes/Job advert sample/adverts_coded.csv` |
| `map_variables.csv`, `map_links.csv`, `map_loops.csv`, `map_leverage.csv` | The system map |
| `map_coverage.csv` | Where each element of the model sits on the system map |
| `model.csv` | The model's version and date, the role the documents highlight (`focus_role`) and the address of the repository, used for links in the PDF documents |

The prose of the two role documents is in `meta-model/text`. It is not model data: it is text with markers that the build fills from the data.

To check the data and regenerate every view:

```
python meta-model/build/build.py
```

The build stops with an error if any of these fails:

1. Every ID is unique and every reference points to something that exists.
2. Every input item has exactly one kind and a place in the model.
3. Each of the 95 skills of the Skills index lands in exactly one place.
4. The role side is complete for every role.
5. Every skill belongs to one area and one phase of that area.
6. Every level of every area has all three statements.
7. No role is given a reach that its skill level cannot sustain.
8. No role requires level 5, and no role requires a capped skill above its cap.
9. Every role has both gates in every area.
10. Every choice requirement can be met.
11. No level, reach or pillar falls from left to right.
12. Each area's level agrees with its skills under the roll-up rule.
13. Every board item is matched to a change in the model or waits for a named area.
14. Every decision check holds.
15. Every area is marked mandatory or elective for every role; the first role has no electives; every later role has at least one mandatory area.
16. The number of methods asked on entry is not above the full number and not below the number of the role before.
17. Every role has a track record, and its counted thresholds do not fall from left to right.
18. Every capability area has a column in the job advert sample.
19. Every element of the model has a place on the system map, joined by a path of links.
20. Every function draws on a capability area, every area is drawn on by a function, every role's part in every function is stated, and at least one role performs each function.
21. Every area that is mandatory for a role is drawn on by a function the role has a part in.
22. Every service belongs to one function the role has a part in.
23. Every toolkit item belongs to one area, and a role's surroundings name at least one client and exactly one sponsor.
24. Every marker in the text of the role documents can be filled from the model, and every link in them leads to a file or a heading that exists.
25. Every role has one job level on the track that holds the ladder; its typical level lies inside its range; and every level it names is defined.
26. No job level falls from left to right; exactly one track holds the ladder, and that track has exactly one career level.

The list as the build runs it is printed at the end of the model document, under "Checks run".

### 13.1 Profiles and versions

The model in `meta-model/data` is generic: it describes the four roles as the industry defines them. An organisation that uses the model adjusts it through a profile in `profiles/NAME`. `README.md` says how to work with a profile. The rules of the method are these.

| Rule | Why |
|---|---|
| A profile holds only the rows that differ, matched to the generic rows on their ID columns | A row the profile does not name keeps following the generic model, also when that model is corrected later |
| A profile changes values in rows that exist. It cannot add a row or remove one | The shape of the model is the same everywhere, so a tailored role can be compared with the generic one line by line |
| Every check in the list above runs on the model with the profile laid over it | A tailoring that breaks the ladder fails the build |
| A text file in a profile replaces the generic text file whole | Sentences cannot be merged row by row |
| Everything specific to an organisation stays in its profile and in its output folder | The generic model stays reusable and can be published |

A build has a version of two whole numbers.

| Number | What it counts | Where it is set |
|---|---|---|
| First | The version of the generic model | `version` in `model.csv` |
| Second | How often the profile has been adjusted since that generic version. It is 0 for the generic model | `adjustment` in `profiles/NAME/profile.csv` |

A profile names the generic version it was written against. Once the generic model has moved to a new version, the build refuses the profile until it has been reviewed against that version and its adjustment number set back to 0. Each build is written to `dist/NAME/<version>`, so the generic and the tailored documents have the same layout and can be compared.

What raises the number: any change to a value or to a table. A change to layout or wording does not; it is rebuilt into the newest version folder only. A version folder is final once a newer version exists, and is never rebuilt after that, because the documents in it may be what someone was measured against.

The version of the method, at the top of this document, is counted separately from the version of the model.

## 14. Basis tags and changes

Every statement, level and link carries one basis tag.

| Tag | Meaning |
|---|---|
| sourced | Taken or adapted from a published source, which is named |
| board | Taken from the workshop board |
| decided | Decided by the project owner |
| derived | Carried over from the Skills index |
| proposed | Proposed in this project and not yet confirmed |

To change the model, edit the data files and run the build. The spreadsheet and the other views are generated and are overwritten on every build. The build also writes three documents to the top of its output folder, `dist/generic/<version>`. The role they highlight is set by `focus_role` in `model.csv`.

| Document | How it is made |
|---|---|
| The one-page role comparison (HTML and PDF) | Entirely from the data |
| The positioning overview and the role definition (markdown and PDF) | From the text files in `meta-model/text`. A marker such as `{{reach:ATC}}` or `{{table:services:ATC}}` is replaced by a value or a table from the data. To change wording, edit the text file; to change a level or a number, edit the data. The build stops if a marker cannot be filled |

## 15. What changed between versions

Each version's changes are in its release notes, in `meta-model/releases`: a written account of
what the release means, and a list of what changed in the model, generated so that it cannot
drift from the data. The table that used to be here, comparing version 0.1 with 0.2, is in the
notes for version 1, which is where the rest of the 0.x drafts are described as well.

## 16. What the version 0.2 pilot showed

The pilot's results were the first form of the model document, which is now [dist/generic/3.0/views/Meta-model.md](../dist/generic/3.0/views/Meta-model.md).

1. **The inputs sort cleanly.** The workshop board, the role brief and the repository description hold 83 items once compound items are split. Every one has a class and a place. 34 are capabilities, 15 describe roles, 11 describe situations, and only 2 describe performance and 6 outcomes. The inputs say much about what a person can do and little about what is observed and achieved, which is where the outcome statements had to be written new.
2. **Most of the model is still ahead.** 45 items have a place in the pilot; 38 wait for areas that are not built yet, mainly coaching, leadership, delivery and project management, and ways-of-working design.
3. **With every role at level 4 or below, roles are told apart by more than level.** In facilitation, the Agile Team Coach, the Agile Coach and the Enterprise Agile Coach all enter at level 4. They differ in reach and in the skills that reach adds: designing multi-team events, leading a crew of facilitators, large-group methods. In change and transformation they differ in level as well.
4. **Step 2 is the smallest step**, at 6 against 11 and 9. This agrees with the board, where step 2 is the lightest stack. It is not below half the largest, so it is not flagged.
5. **The model makes seven changes that the board does not mention.** Step 1 adds the second pillar, which comes from the role brief. Steps 2 and 3 each raise facilitation reach and add the skills that go with it. Step 2 also adds methods, and step 3 raises the second pillar. The ladder view marks all seven.
6. **One loop is self-amplifying: team self-sufficiency.** Coaching makes teams self-sufficient, which frees time for more coaching. The two span spirals, the credibility loop, earned reach and mastery are amplifying. The leverage points follow from this: where the coach spends its time, the number of teams per coach, and the administrative load.

### Points proposed here that need your review

| Point | What is proposed |
|---|---|
| Names of the five phases | See, define, design, lead, implement |
| Minimum level for each reach step | For facilitation: level 2 for one team, 3 up to six teams, 4 beyond. For change: level 1 for one team, 2 up to six teams, 3 for a team of teams, 4 beyond |
| Pillar levels P1 to P3 | Written here; only P4 comes from your description of level 5 |
| Second pillar by role | None for the Scrum Master; its own business area at P2 for the Agile Team Coach; any one at P2 for the Agile Coach; any one at P3 for the Enterprise Agile Coach |
| Further methods by role | 0, 2, 4 and 6 of the 11 in the Skills index, with one and two scaling frameworks at the upper two roles |
| Period for confirmation | 6 months for the first two roles, 12 for the upper two |
| Behaviour and outcome statements | Written here for both areas; the skill statements are adapted from the Agile Coaching Growth Wheel |
