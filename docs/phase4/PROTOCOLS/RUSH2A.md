# RUSH2A — local prospective protocol v1.0.1.

Editorial amendment of 24/12/2026 to the original in 581dac3. Corrects the draft path after moving the folder, spaces and spelling. Preserves variables, criteria and analyses. No outcome was accessed.

Status: **ACCESS BLOCKED**. Protocol written before any individual data; current execution limited to contract and synthetic testing. No clinical validation, estimated effect or claim of novelty. Axis 2: N4, profile 3/2/2/3/3.

## Single Question

The mean sensitivity of functional transition points **of basal static perimetry** adds forecast of **EZ OCT area at 48 months, mm2**, besides EZ area and basal static mean sensitivity? The structural outcome does not represent visual benefit or causal effect. The source 42986169 has already studied overlay SP–OCT and the other three articles have already studied FTP and natural history; the incremental question remains untested here.

## Population, eye, visits and quality

Only primary cohort RUSH2A, ≥8 years, biallelic USH2A confirmed according to original adjudication, rod-cone degeneration, baseline BCVA ≥54 letters, III4e ≥10° in all meridians and stable fixation. Use only indicator of **original study eye**, defined by the best baseline BCVA; do not recreate the rule in tie, do not choose by follow-up or result. No clear indicator, no reason to exclude. A participant is a unit; points and repetitions are not participants.

Use nominal visit 48 months and original time elapsed, accepting only window 48±6 months, reporting distribution; if there is more than one, use less distance to 48 months, tie by the original identifier in lexical order. Do not replace with later visit. Intermediate visits are not predictive. Main analysis requires baseline EZ and 48 months of graduation, same unit area mm2 (never width μm), original static grid confirmed and at least two of the three valid basal repetitions. Valid test: complete, correct grid, quality approved by the reading center and reliability factor ≤30. Pre-specified robustness sensitivity: require three repetitions and exclude false-positive ≥ 15% when these fields exist. Not to assume that absence of flag means approval.

The form says 185pt grid and 186 thresholds. 40157442 calls 186-points historically185; 42986169 confirms center tested twice. Dictionary should resolve IDs, location and repetition. Calculate mean of duplicate measurements of the same location within repetition; then mean between valid repetitions; all sites used require the same valid repetitions. No official map of peripheral adjacency and global mean convention, block derivation, without rebuilding neighbors by proximity or OCT. Point value not seen/under the range did not turn zero for convenience: apply only encoding explained by the custodian and maintain censorship flags.

## A single definition of the transition

Explicit adaptation of the rule published in 39382872/40157442: for each basal static site with mean sensitivity ≥8 dB and 1–4 adjacent neighbors more peripheral provided by the official grid, calculate fraction with drop ≥7 dB. Candidate requires at least one neighbor qualified. Select all candidates from the largest fraction, then include the entire group from the next fraction until there are ≥5 locations; preserve draws without ordering by EZ or the outcome. If less than 5 candidates, exclude principal analysis with motive. The only additional predictor is the basal mean dB of these sites (MSFTP_SP_BL). To publish that the aggregation of ≥2 repetitions and integral preservation of draws are prospective local choices, not literal reproduction of all published variants. Do not test alternative definitions, cuts adjusted by 48 months examination, ribbons OCT, MP or follow-up data to optimize selection.

## Frozen models and evaluation

Compare three predictions in the same sample and partitions: P=base EZ (persistence); B=linear regression with baseline intercept+EZ+base static mean sensitivity; A=B+MSFTP_SP_BL. No interactions, selection by significance, hyperparameter research or other predictors. Standardization of predictors uses only training. Ordinary return by QR/SVD; singular matrix makes execution blocked, without choosing another model after seeing performance. Negative predicted values are reported as extrapolations; also present zero-floor sensitivity also applied to A and B, without replacing main. No artificial roof.

Internal validation only: five partitions per participant, fixed randomization with 4702 seed on ordered IDs. The same assignment serves the three models and all the eyes/visits of the individual, if auxiliary tables contain them. No partition per point, eye or visit. Require ≥50 full participants and ≥10 per test partition; below that, register failure and do not perform inferential comparison. Separate possible external validation as new protocol/cohort; do not call internal independent validation result.

Main: MAE out-of-fold mm2 and paired difference MAE(A)−MAE(B), and A−P; negative values favor A. Report out-of-fold calibration (observed versus predicted intercept/slope; mean bias), prediction dispersion, baseline EZ quantiles error predefined by training data, without changing the model. Uncertainty: 2000 resamples of participants, same units and multiplicities for all models, 95% percentile interval of the difference of absolute errors out-of-fold. Interval is conditional on fixed partitions and predictions, does not capture all selection/training uncertainty; inform this limitation. Exploratory inference, no p-value confirmed. No clinically important potency or difference has been established.

## Losses, floor, ceiling and band restriction

Flux per step with denominators: eligible, eye indicator, repetitions/quality, ≥5 FTP, baseline OCT, OCT at 48 months, window, complete. Do not impute outcome or use last-observation-carried-forward for loss: persistence is only predictive comparator. Compare baseline EZ and SP, quality and presence of FTP between complete and lost; unknown causes remain unknown. If viability allows in future, any loss weighting requires amendment prior to access; not implemented now.

Describe instrumental floors and ceilings as dictionary, fraction of censored points and EZ=0; do not remove floors after observing performance. Repeat descriptive metrics in pre-fixed subgroups basal EZ>3 mm2 and ≤3 mm2, SP mean>4 dB and ≤4 dB; no new adjustments. These thresholds come from the literature and restrict reach, not efficacy criteria. Sample of better eye/primary cohort and quality exclusion restrict generalization to RP advanced, other genes and both eyes. Oedema/cataract/surgery are descriptive sensitivity flags, without ad hoc post-hoc adjustment.

## Compulsory conference before modelling

Check with release/dictionary and reproduce compatible denominators without forcing identity between analyses: 127 subscribers; 105 primary; 103 SP with ≥2 times; 80 paired KP (40157442); 101 OCT and 94 MP with ≥2 times (40324556); 95/103 completed 4 year visit (39382872); 315 expected basal overlays, 279 available/96 eyes, 92 48 months/86 overlays (42986169). These values are not the n of complete pairs of this protocol. Any divergence requires log and clarification before results; legitimate maintenance of release can explain difference without editing the source.

## Gates and decision

Require documented authorization, applicable DTPA/terms signed by competent person, appropriate formal ethical determination (approval/dispensation/non-human research according to jurisdiction, never self-declared), storage outside Git with minimum access and elimination time. Check dictionary, grid, variables and counts before unlocking. Do not publish IDs, individual genetics, images or small cell tables. Only publish permitted aggregates and approved code.

Advance a replication only if point incremental gain occurs against B and P, interval does not indicate relevant damage and calibration/quality are acceptable under criteria defined with experts before data; this does not confirm biomarker. If range includes zero, inconclusive result; if MAE it does not improve, does not support increase; failure of access, grid, n or quality implies blockage. The absence of validated clinical threshold prevents the declaration of clinical usefulness even with MAE Smaller.

Primary sources: [42986169](https://pubmed.ncbi.nlm.nih.gov/42986169/), [40324556](https://pubmed.ncbi.nlm.nih.gov/40324556/), [40157442](https://pubmed.ncbi.nlm.nih.gov/40157442/), [39382872](https://pubmed.ncbi.nlm.nih.gov/39382872/). Audit and draft: [RUSH2A_ACESSO](../RUSH2A_ACCESS.md). Contract does not receive clinical data: `scripts/phase4/rush_contract.py`.
