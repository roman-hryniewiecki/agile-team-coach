# Job advert sample: collection and coding notes

Date of collection: 3 December 2026.

The coded data is in `adverts_coded.csv` in this folder: 128 adverts, one row each, 30 columns.

## 1. What was collected

Adverts in English, dated 2025 or 2026, for roles that work with software, cloud, data or IT teams, under four title groups. An advert was counted only when its text was read and showed duties and requirements. Search-result snippets were not counted.

| Title group | Code | Adverts | Target |
|---|---|---|---|
| Scrum Master | SM | 39 | 25 to 40 |
| Agile Coach | AC | 35 | 25 to 40 |
| Enterprise Agile Coach | EAC | 15 | 25 to 40 |
| Agile Delivery Lead or Manager | ADL | 39 | 25 to 40 |
| Total | | 128 | |

The Enterprise Agile Coach group is below the target of 25. Every source in section 2 that has a search was searched for this title and its variants, and these 15 are all the usable adverts found. See section 4.

How titles were assigned to groups:

- SM: titles that are "Scrum Master" with or without a seniority word or a qualifier (for example "Senior Scrum Master", "Agile Scrum Master", "Scrum Master (Payments)"). Titles that combine Scrum Master with another role (project manager, product owner, analyst, developer, Release Train Engineer) were left out.
- AC: titles with "Agile Coach", "Agile Team Coach" or "Team Coach", including Senior, Lead and Principal. Titles that add another named role were left out.
- EAC: titles with "Enterprise Agile Coach", "Agile Transformation Coach" or a close wording of these (9 adverts), and looser variants: "Agile Transformation Lead", "Agile Transformation Consultant", "Agile Transformation Manager" and "Executive Agile Coach" (6 adverts: EAC-004, EAC-006, EAC-007, EAC-008, EAC-010, EAC-012). No advert titled "Business Agility Coach" or "Enterprise Coach" was found.
- ADL: titles that hold both "Agile" and "Delivery Lead" or "Delivery Manager" (for example "Agile Delivery Manager", "Senior Agile Delivery Lead", "Lead Delivery Manager - Agile"). Plain "Delivery Manager" and "Delivery Lead" titles were not used, although many were available.

## 2. Sources

### Sources that worked and supplied adverts

| Source | SM | AC | EAC | ADL | Total |
|---|---|---|---|---|---|
| freehire.me (aggregator that copies adverts from employers' applicant-tracking boards) | 0 | 24 | 5 | 25 | 54 |
| Dice.com (United States; search pages and job pages) | 4 | 3 | 4 | 4 | 15 |
| Workable job search (jobs.workable.com, public search interface) | 9 | 0 | 1 | 2 | 12 |
| Himalayas.app (public jobs search interface) | 9 | 1 | 0 | 1 | 11 |
| JobTech historical adverts (Swedish Public Employment Service, open interface) | 5 | 2 | 0 | 2 | 9 |
| Reed.co.uk (United Kingdom) | 6 | 0 | 0 | 2 | 8 |
| MyCareersFuture (Singapore government jobs portal, open interface) | 4 | 0 | 0 | 0 | 4 |
| SmartRecruiters (public job search and posting interface) | 2 | 0 | 0 | 1 | 3 |
| justjoin.it (Poland) | 0 | 1 | 1 | 1 | 3 |
| Employers' own Workday career pages | 0 | 1 | 1 | 0 | 2 |
| ClearanceJobs.com (United States) | 0 | 1 | 0 | 1 | 2 |
| Employer's Lever board (jobs.lever.co) | 0 | 1 | 0 | 0 | 1 |
| IT Jobs Watch (United Kingdom) | 0 | 1 | 0 | 0 | 1 |
| Recruiter's own site | 0 | 0 | 1 | 0 | 1 |
| Hays.co.uk (United Kingdom) | 0 | 0 | 1 | 0 | 1 |
| Shine.com (India) | 0 | 0 | 1 | 0 | 1 |
| Total | 39 | 35 | 15 | 39 | 128 |

The `source_url` column gives the page or copy that was read for each advert.

### Sources that could be read but supplied nothing to the final file

- No Fluff Jobs (Poland): two adverts read; both were left out as duplicates or by the cap of 40.
- Greenhouse, Lever and Ashby boards found through web search: the public interfaces answer, but 8 of the 10 adverts that web search pointed to had closed (HTTP 404). One Lever advert was used; one Ashby advert was not in English.
- Jobgether's board on Lever: 4,094 postings read, none with a coach title.
- Totaljobs (United Kingdom) and Irishjobs (Ireland): search pages readable; the results showed no Enterprise Agile Coach titles, and no job pages were taken for the other titles.
- Pnet and CareerJunction (South Africa), Jora (Australia), Trade Me (New Zealand), iimjobs and hirist (India): search pages readable; they were searched for the Enterprise Agile Coach titles only and showed none.
- Stepstone.de: readable; not used (German-language market).
- NHS Jobs (United Kingdom): search page readable; not harvested.
- Remotive and Jobicy: the search returned unrelated jobs. RemoteOK and Working Nomads: readable; not used.
- Arbeitnow (Germany): 14 pages of listings read, no coach titles; the 15th request returned HTTP 429.
- Built In and Welcome to the Jungle: pages load, but the results are not in the page text.
- USAJobs: the historic announcements interface answers without a key but holds no duties text; the search interface needs a key. Not used.
- Civil Service Jobs (United Kingdom): the start page loads; searching needs a form session. Not attempted further.
- Wayback Machine: no archived copy for 12 of 13 closed adverts checked; index queries by title timed out or returned HTTP 503.

### Sources that refused automated reading (not retried, not worked around)

- HTTP 403: findajob.dwp.gov.uk, adzuna.co.uk, cwjobs.co.uk, cv-library.co.uk, seek.com.au, jobgether.com, theladders.com, careerbuilder.com, bayt.com, and the Workday career pages of five employers (two other Workday pages could be read).
- HTTP 429 after about 40 requests: himalayas.app. The adverts already fetched were kept; no further requests were made.
- Other failures: jobserve.com (HTTP 400), technojobs.co.uk (redirect not followed), jobbank.gc.ca (connection reset), the live JobTech search interface (certificate error; the historical interface was used instead).
- LinkedIn, Indeed and Glassdoor were not attempted, because they blocked the earlier attempt.

## 3. Adverts per title group and per country

Country is where the job is based according to the advert.

| Country | SM | AC | EAC | ADL | Total |
|---|---|---|---|---|---|
| United States | 7 | 8 | 10 | 7 | 32 |
| United Kingdom | 7 | 3 | 1 | 10 | 21 |
| India | 3 | 3 | 1 | 3 | 10 |
| Sweden | 5 | 2 | 0 | 2 | 9 |
| Australia | 0 | 3 | 1 | 3 | 7 |
| Canada | 1 | 3 | 0 | 2 | 6 |
| Egypt | 2 | 0 | 0 | 3 | 5 |
| Singapore | 4 | 0 | 0 | 0 | 4 |
| Germany | 1 | 1 | 1 | 0 | 3 |
| Poland | 0 | 1 | 0 | 2 | 3 |
| Portugal | 0 | 1 | 1 | 1 | 3 |
| Belgium | 1 | 1 | 0 | 0 | 2 |
| Bulgaria | 1 | 1 | 0 | 0 | 2 |
| Denmark | 0 | 1 | 0 | 1 | 2 |
| Jamaica | 1 | 1 | 0 | 0 | 2 |
| Netherlands | 0 | 2 | 0 | 0 | 2 |
| Spain | 0 | 1 | 0 | 1 | 2 |
| Brazil | 0 | 0 | 0 | 1 | 1 |
| Colombia | 1 | 0 | 0 | 0 | 1 |
| Georgia | 1 | 0 | 0 | 0 | 1 |
| Ireland | 0 | 1 | 0 | 0 | 1 |
| Kenya | 1 | 0 | 0 | 0 | 1 |
| Luxembourg | 0 | 0 | 0 | 1 | 1 |
| Mexico | 1 | 0 | 0 | 0 | 1 |
| Not stated | 0 | 1 | 0 | 0 | 1 |
| Philippines | 1 | 0 | 0 | 0 | 1 |
| Romania | 0 | 1 | 0 | 0 | 1 |
| Saudi Arabia | 1 | 0 | 0 | 0 | 1 |
| South Africa | 0 | 0 | 0 | 1 | 1 |
| United Arab Emirates | 0 | 0 | 0 | 1 | 1 |
| Total | 39 | 35 | 15 | 39 | 128 |

## 4. Limits of the sample

How the sample is skewed:

- **It is a snapshot of late 2026, not of two years.** 113 of 128 adverts are dated August to December 2026 and only 5 are from 2025. Closed adverts could rarely be read: the boards remove them and the web archive holds almost none.
- **English only.** More than 300 advert records were left out for language, mostly Swedish, German, French, Portuguese, Spanish and Dutch. This removes most of the continental European adverts, and it matters most for the Agile Coach title, which is common in those markets.
- **Two countries carry 41% of the sample.** The United States and the United Kingdom supply 53 of 128 adverts. 10 of the 15 Enterprise Agile Coach adverts are from the United States, several of them from government contractors that ask for SAFe.
- **One aggregator supplies 54 of 128 adverts** (freehire.me), including most of the Agile Coach and Agile Delivery Lead groups. Its copies come from employers' own boards, so those two groups lean towards employers' adverts. The Scrum Master group comes from general boards (Workable, Himalayas, Reed, Dice), where many adverts are placed by recruiters and staffing firms and are shorter and more generic.
- **Three groups were cut down to 40, not sampled at random.** About 190 Scrum Master, 114 Agile Coach and 124 Agile Delivery Lead adverts passed the filters. The 40 in each group were chosen by rotating over sources and countries, with at most two adverts per employer (one for Scrum Master). The country mix inside these groups is therefore a result of the rotation and does not show market shares.
- **The Enterprise Agile Coach group is small and partly loose.** 15 adverts, of which 9 carry a strict title and 6 a looser one (see section 1). One advert moves a percentage by about 7 points. EAC-010 and EAC-012 share about a third of their text and may be two vendors' adverts for the same government contract.
- **Grouping is by title as written, and some texts do not fit their title.** The texts of AC-021, AC-022 and AC-032 describe a Release Train Engineer. ADL-010 and ADL-017 say the role is a Scrum Master in practice. ADL-016 is mostly about a cyber security platform. ADL-035 is a generic template. SM-003 asks for full ownership of delivery.
- **The Agile Delivery group leaves out the plain "Delivery Manager" title,** which is the usual title in the United Kingdom public sector. No advert from Civil Service Jobs is in the sample.
- **The employer column holds the advertiser.** Where a recruiter or staffing firm placed the advert and did not name the client, the recruiter is recorded.

How the coding limits what the numbers mean:

- An area is coded 1 only when the advert's duties, requirements or nice-to-have lists say it in words. The job title, the company description and the benefits list were not coded. The percentages therefore show what adverts mention, which is less than what the roles need.
- Rules that decided borderline cases: the word "coach" in a title or as a past job title is not coaching; "servant leader" alone is not leadership; working with the Product Owner alone is neither leadership nor product; Jira and similar tools are not technical literacy; "continuous improvement" alone is measurement and improvement, not ways-of-working design; facilitating a sprint planning meeting alone is facilitation, not delivery management.
- `people_served` uses these steps: executives (executives, C-level, board), senior_leaders (senior leadership, directors, heads), managers (managers, team leads, "leadership" without "senior"), team (team members, Product Owner, unspecified stakeholders). Some coders counted "executive reporting" as working with executives.
- `delivery_accountable` is 1 when the advert makes the role holder accountable or responsible for delivery, deadlines or budget. Supporting or enabling teams to deliver is 0.
- Coding was done by four coders (separate runs of an AI model) from one written codebook, each on a batch that mixed all four title groups, and then checked by a lead coder. Eight adverts were coded by all four: they agreed on 98.7% of the pairwise comparisons over the 14 areas. The least consistent fields were `product_value` (unanimous on 5 of 8 adverts) and `delivery_accountable` (6 of 8). On the shared adverts the majority code was used.
- After comparing the coders, the lead coder recoded `self_mastery_ethics` for all adverts under one rule (a personal quality asked of the candidate, not a culture the role should foster or a company value), set three `delivery_accountable` cells and one `product_value` cell to 0, and blanked four `teams_stated` values that rested on a singular "team" and not on a stated number. One advert (EAC-015) was added late and coded by the lead coder alone.
- 11 long adverts were coded on their first 9,000 characters: SM-019, AC-005, AC-007, AC-016, AC-023, AC-030, ADL-006, ADL-010, ADL-019, ADL-022, ADL-023.
- `salary`, `years_experience` and `certifications` are as stated in the adverts, in mixed currencies, periods and wordings.

Adverts removed after reading (12): three whose text was an aggregator's short summary or a different job's text, two with too little text to code, four with a hybrid or mismatched title, two duplicates of another advert in the sample, and one that was not an IT role. About 1,400 advert records were read in total; 456 passed the filters; 139 were selected; 12 were removed and one was added.

## 5. Capability areas asked for, by title group

Count of adverts that ask for each area, and the percentage of the group.

### Scrum Master (SM), 39 adverts

| Capability area | Adverts | Percentage |
|---|---|---|
| facilitation | 38 | 97% |
| coaching | 34 | 87% |
| team_development | 38 | 97% |
| teaching_mentoring | 14 | 36% |
| agile_lean_practice | 39 | 100% |
| ways_of_working_design | 12 | 31% |
| delivery_project_management | 34 | 87% |
| measurement_improvement | 36 | 92% |
| change_transformation | 8 | 21% |
| leadership_management | 29 | 74% |
| advising | 0 | 0% |
| product_value | 30 | 77% |
| technical_literacy | 23 | 59% |
| self_mastery_ethics | 5 | 13% |

### Agile Coach (AC), 35 adverts

| Capability area | Adverts | Percentage |
|---|---|---|
| facilitation | 27 | 77% |
| coaching | 34 | 97% |
| team_development | 28 | 80% |
| teaching_mentoring | 28 | 80% |
| agile_lean_practice | 35 | 100% |
| ways_of_working_design | 24 | 69% |
| delivery_project_management | 17 | 49% |
| measurement_improvement | 33 | 94% |
| change_transformation | 32 | 91% |
| leadership_management | 33 | 94% |
| advising | 13 | 37% |
| product_value | 18 | 51% |
| technical_literacy | 19 | 54% |
| self_mastery_ethics | 6 | 17% |

### Enterprise Agile Coach (EAC), 15 adverts

| Capability area | Adverts | Percentage |
|---|---|---|
| facilitation | 12 | 80% |
| coaching | 15 | 100% |
| team_development | 6 | 40% |
| teaching_mentoring | 12 | 80% |
| agile_lean_practice | 15 | 100% |
| ways_of_working_design | 13 | 87% |
| delivery_project_management | 8 | 53% |
| measurement_improvement | 15 | 100% |
| change_transformation | 15 | 100% |
| leadership_management | 15 | 100% |
| advising | 5 | 33% |
| product_value | 8 | 53% |
| technical_literacy | 8 | 53% |
| self_mastery_ethics | 2 | 13% |

### Agile Delivery Lead or Manager (ADL), 39 adverts

| Capability area | Adverts | Percentage |
|---|---|---|
| facilitation | 29 | 74% |
| coaching | 27 | 69% |
| team_development | 35 | 90% |
| teaching_mentoring | 19 | 49% |
| agile_lean_practice | 39 | 100% |
| ways_of_working_design | 26 | 67% |
| delivery_project_management | 34 | 87% |
| measurement_improvement | 38 | 97% |
| change_transformation | 14 | 36% |
| leadership_management | 39 | 100% |
| advising | 9 | 23% |
| product_value | 25 | 64% |
| technical_literacy | 26 | 67% |
| self_mastery_ethics | 4 | 10% |
