# Plans of Cycle 6

Each plan is a file of `manifests/cycle6/plans/`, written before its computation and pinned by
`manifests/cycle6/cycle6.sha256` together with the code, the tests and the results. A plan is not edited after its run: a
change gets a new identifier and the label post hoc.

Every plan below concerns data or results that were already read. None is an independent pre-registration.

| Plan | Question | Grade | Written | Decision rule |
|---|---|---|---|---|
| `C6-AUDIT-1.json` | Do the recorded numbers follow from the recorded inputs under the recorded rules? | check of F1 and F2 records; adds no evidence grade | before the first comparison; the auditor knew the results | exact equality for counts, fractions, labels, verdicts; six decimals for stored decimals; changes no verdict |
| `C6-INFLUENCE-1.json` | What does the sorted-cone difference depend on: genes, retinas, identity genes, strain, unit? | F2 exploratory, post hoc, strain-confounded | after C5-SORTED/1 was read, before any influence number was computed | gives no verdict; four summary tokens and a wild-type yardstick with its reading rule fixed beforehand |
| `C6-REFIT-1.json` | Does a verdict change when the whole statistic is computed again for every assignment? | part A F2 exploratory post hoc; part B F1 on development seeds only | before the refit was run | the registered verdict rule, unchanged; the sealed seed is never run |
| `C6-PANEL-1.json` | How much of the change between the two bulk readings comes from the reference and how much from the outcome panel, on the path reference first? | F2 exploratory, post hoc | before reading B was computed; readings A and C were known | gives no verdict; tokens fixed beforehand; Holm over 14 tests; stated beforehand that three against three cannot reach 1/20 |
| `C6-SIGNALS-1.json` | Does a pattern of cone genes repeat across the open contrasts (O01), and what speaks for and against a compensatory reading of discordant genes (O02)? | F2 exploratory, descriptive; one F1 example in a separate file | after C6-INFLUENCE/1 was read, before the tables were computed | gives no verdict; no new test; the functional level is not run without a paired light response |
| `C6-REVIEW-1.json` | Does any merged verdict change when each defect named by the reviewer is corrected? | F1 for the synthetic parts, F2 exploratory for the rest | after the refit of part A was read, before the depth check | frozen files are not edited; a change of verdict is reported and the old verdict stays in its record |
| `C6-NOVELTY-1.json` and `C6-NOVELTY-1a.json` | Has the same comparison been published, has a close one, or did the recorded searches find neither? | literature search; adds no evidence grade | `1` before any query; `1a` (three narrower queries) after the first hit lists were read, and marked post hoc | a search that finds nothing leaves novelty unknown; no label of originality exists |
| `C6-MODELS-1.json` | Which causes give the same observations, what would separate them, and how do the reading rules behave on tables whose truth is known? | F1 (simulations, identifiability); F2 descriptive (evidence matrix) | before the first simulation; two post hoc items are marked: the damage marker as a secondary effect of two more hypotheses, and the diagnostic of the discordance flag | no verdict; the worst scenario of each rule is reported, never an average |
| `C6-STRATEGY-1.json` | Why did the screen of Cycle 5 find no eligible cohort, what do the contracts of D02, G4 and G6 still lack, and which measurement would change a decision? | metadata and planning; the correlation table is F2 exploratory, post hoc | before the audit of the screen, the two searches of GEO, the correlation table and the two rankings; the plan states in advance that six retinas cannot give an edge | no verdict; hypotheses are ranked by dominance inside one context, measurements by dominance and then under three sets of weights; no position is a probability |
| `C6-ATLAS-1.json` | Which cone states were observed together, in what order were events first detected, and is any recovery window estimable? | descriptive; author statements not reanalysed, project rows F2 | after the claim table was read for its structure and before any event, relation, edge or window was computed; the plan states in advance that the levels inside one animal or cell are expected to be empty | A BEFORE B only if the first age with A is at most the last age without B; otherwise the order is indeterminate; without an earlier worsening and a later improvement in one unit the window is not estimable |

## Attempts that failed, kept

The audit code was wrong three times before it agreed with the records (the smallest attainable p for unequal groups, the
point estimate of an interval that is not finite, and the scale of one array). Each failed run is kept in the `attempts`
field of its result file and listed in `AUDIT.md`. In all three the record was right.

## Multiplicity

C6-INFLUENCE/1 fixes its families in the plan: Holm over the 10 tests of the five declared panels on two scales, and Holm
over the 12 single genes. Other numbers of that plan are descriptive and carry no claim of significance.

## Pages and product files without a plan of their own

The products inventory, the Explorer, the internal draft and the closing pages compute nothing new. They read stored results and are rebuilt by
`python -m retina_cycle6 report`. The window rule in `retina_cycle6/atlas.py` (`window_status`) restates the recovery rule of `C6-ATLAS-1.json` as a
function for tests; it was added after the result and changes no stored value.

