# Can visitors use Retina Lab independently?

**Planned pilot.** This protocol reports no enrollment or results. It tests comprehension and ease of use. Each group tests one task. Results apply only to those task and audience pairings. Do not score the website’s practice quizzes. This pilot cannot establish clinical safety or effectiveness.

## Set up

Use one fixed English build and a fresh session at the homepage for each volunteer. Check the three guides and the linked articles before starting. Obtain any required local ethics and accessibility review. Invite separate groups of ten consenting adults each. Include people with low vision who use magnification and screen readers in the patient and family group. Offer audio, large print, keyboard access, breaks and the person's own assistive technology. Allow setup time.

Read this invitation aloud or provide it in accessible text.

> We are testing the website. Participation is voluntary and will not affect your care. We will use fictional examples. Please leave out personal information. We will tally only group counts, so we cannot retrieve an individual answer later. You may stop at any time. May we begin?

Proceed only with consent. Do not record sessions, names, diagnoses, reports, quotes, screen contents or individual scores. Keep aggregate tallies outside the repository. Use different volunteers for each group and count each person once.

## Run one task per person

Read only the prompt in their row. Let the volunteer find the relevant guide independently. Repeat the question if necessary. Give no hints. Count a success only if the person finds the guide and meets **all** the criteria without coaching. Accommodations are allowed throughout.

| Group and guide | Prompt | What earns a success |
|---|---|---|
| Adults with RP and relatives · `#vision` | “Someone can thread a needle under a bright lamp but misses a chair beside them in a dim restaurant. How would you explain that to a friend? What might a letter chart miss?” | In their own words they distinguish fine central detail, noticing objects off to the side and seeing in low light. They explain why a letter chart alone cannot settle the question. No medical terms required. |
| Doctors and residents · `#genetics` | “A family sees a variant of uncertain significance in a gene mentioned in a trial. They ask if that explains the condition and when reading will become difficult. Use the guide to explain it to them.” | Within two minutes of beginning the explanation, they explain uncertainty in plain language, distinguish a gene name from a confirmed genetic cause and explain why a personal timeline cannot be inferred. |
| Specialists and researchers · `#treatment` | “An editor proposes the headline ‘Two gene therapies stop sight loss in RP.’ Check both studies against their original publications. What would you change?” | They locate both sources, identify each population, distinguish the one-year RPE65 mobility benefit from evidence of slowed decline, and separate the missed XIRIUS primary responder outcome from a secondary sensitivity signal. They reject generalization to all RP. |

Facilitator references include [RPE65](https://pubmed.ncbi.nlm.nih.gov/28712537/) and [XIRIUS](https://pubmed.ncbi.nlm.nih.gov/38423215/). Hide the rubric until the answer is complete.

## Stop and score

- Stop immediately on withdrawal or distress. Respect withdrawal before tallying. Pause testing for an inaccessible essential step. Address it before resuming.
- A claim of a personal diagnosis, guaranteed benefit, eligibility, cure or personal prognosis from a guide is **critical**. Stop, correct the misunderstanding with a qualified clinician and pause the pilot for review. Count the session once under critical and never under success.
- Count consented attempts under assessed, including difficulty finding a guide or needing coaching. A corrected answer after instruction does not change the tally. Preserve failed rounds separately. Use fresh groups after changing the build.

## Check anonymous totals

Open [Facilitator.html](Facilitator.html) in a browser for the offline script and scoring worksheet. It needs no installation and stores nothing automatically. The print button produces a facilitator copy. The CSV button saves the totals for the optional command-line check.

Use this tally sheet on paper or copy the totals into the CSV template. A critical misunderstanding counts once per affected participant, even if repeated.

| Group | Assessed | Succeeded | Critical |
|---|---|---|---|
| families | | | |
| clinicians | | | |
| specialists | | | |

From the repository root, choose a new file outside the checkout for each round. Create it once. Fill the three count columns for each group or leave all three blank for a group yet to begin. Run only the check when updating totals.

```sh
python3 scripts/consultation_pilot.py --template > ../pilot-round-01.csv
python3 scripts/consultation_pilot.py --check ../pilot-round-01.csv
```

Require ten assessed and at least eight successes **in each group**, with zero critical errors. Exit codes are 0 for meeting that numerical target, 1 for incomplete or review required and 2 for invalid input. Review accessibility separately. Keep small-group results private.

At seven days, offer a fresh scenario through the same voluntary program. At four weeks, ask clinicians whether they reused a guide. Keep only group totals of responses and successes or reuse, separate from the first round. Without linked records, follow-up describes respondents and cannot measure individual change.
