# Retina Lab 2 · Scientific verification report

**Main result.** The lab ran six reference campaigns, making 148 simulation decisions. Repetition of conditions between campaigns reduces this number to **71 different simulation protocols**. The agent found cases where rival models produce the same observations. The adaptive strategy of choosing the points tied with the fixed grid in the energy tests. The results describe the simulator and published tables. They do not identify a treatment or allow for vision recovery.

[Implementing guide](README.md) · [Results and hashes of the six campaigns](../../manifests/campaigns/reference.json) · [Comparison with five seeds](../../manifests/campaigns/benchmark.json) · [Re-analyses and references](EVIDENCE.md)

## What the agent investigates

The design varies from one dimensionless intensity to one protocol. There are 33 equally spaced levels, from 0 to 0.5 in A and C, and from 0 to 1 in B. Paired replicates share the randomness flows of the [v1 engine](../lab/REPORT.md). Each condition uses instruments with resolution, synthetic noise, detection limit and quality control. Absent and censored channels remain identified. The central empirical range of 95% between virtual replicates describes dispersion. It does not estimate uncertainty in a patient population.

1. Before each measurement, the executor records the question, the intensity, the version and the justification. The maximum level has been reserved since the first round. No value of this level enters the adaptive choice of points or the training of parameters.
2. After the reservation, the grid and the adaptive strategy observe the indices 0, 31 and 16. The grid divides the longest interval. The adaptive strategy multiplies the width by `1 + min(1, 5 × variation)`, with the greatest absolute difference observed between the tips in the same mechanism and time. Missing values do not score. The third strategy draws levels without replacement. A round of B measures the five models with the same increment.
3. When there are two neighbors already measured outside the reserve, the agent generates a new test. It seeks the moment of greatest divergence between maintaining the value of the lower neighbor and interpolarizing the two neighbors. Compare the frozen forecasts with the next measurement. The absolute difference between errors must exceed 0.021 a.u. to separate them. The margin is a computational rule, without statistical significance.
4. From seven rounds, three consecutive rounds with all the indistinguishable challenges end the search. Other reasons for stopping include exhausting the budget, drawings or resources, being cancelled or detecting identity divergence.
5. In isolation, the agent creates and evaluates mathematical approximations of the available signals. The [grammar and tests](CANDIDATES.md) restrict the permitted structures. Human revision can enable an equation as a comparator of future simulations. The system does not rewrite the engine or promote a candidate for biological evidence.

## Reference campaigns

We use seed 42, eight virtual replicates per scenario, five instants and the standard budgets. The 25,920 instrument records include channels with no usable value. The execution may reuse a result with identical identity. Each campaign record preserves the reasons for decisions, even when another policy has already measured the same point.

| Campaign | Assays | Forecast questions | Synthetic result |
|---|---:|---:|---|
| A · RHO | 8 | 5 | On 7 of 8 levels, trafficking distancing disagreed with the signal. Constant signal is a premise. |
| B · Adaptive energy | 30 | 15 | Maximum final ATP difference between M0–M4 of 0.30213 a.u. in increment 1. M3 and M4 coincided with the same capacity. |
| B · Fixed grid | 30 | 15 | Same six levels as the adaptive strategy. Both of them split up. 9 forecasts. |
| B · Random | 30 | 15 | Separated 5 forecasts. The set of questions changed between drawings. |
| C · Glia | 8 | 5 | The marker remained ambiguous in 8 of 8 levels per construction. |
| D · Integration | 42 | 21 | Six rounds of A, B and C. The comparison between domains maintains the species, unit and observable restrictions. |

There were 48 evaluations of candidates, with 28 distinct equation and training identifiers. In the 48 evaluations, 24 results were exploratory, 20 inconclusive and 4 refuted the proposed gain. Repeated records are not independent biological replications. None of the candidates for the reference campaigns have been approved or incorporated.

### Policy comparison

The additional assay evaluated three B strategies with seeds 11, 17, 23, 31 and 42, eight replicates, seven levels and five mechanisms. Each campaign had 35 assays. A pilot's budget was 45. In seed 17, the random strategy stopped at the 40 assay by the criterion of three rounds, and the automatic comparison refused the different sizes. We have set the budget for 35 for all strategies before summarizing the additional assay. This is an exploratory analysis after the pilot.

We compared the linear family on the same intensity reserved, requiring equality of hash of test observations in each pair of mechanisms. The result is the average absolute error (MAE) with equal weight by mechanism, followed by simple mean between seeds. Minor is better for that target.

| Strategy | Average MAE in reserve, a.u. | Observation |
|---|---:|---|
| Fixed Grid | 0.013366 | Same indices in the five seeds |
| Adaptative | 0.013366 | You picked out exactly the grid indexes in these campaigns. |
| Random | 0.010264 | Less error in four of the five seeds |

The test position at the extreme favors certain training point distributions. Five seeds, one intensity reserved and one type of approximation do not support general superiority. M3 and M4 coincide and enter separately into the descriptive mean of the five mechanisms. Counting separate challenges depends on the questions asked and does not measure the accuracy in the reserve. The adaptive strategy remains experimental. The [v1 gap ranking](../../retina_lab/analysis/planner.py) remains available.

## Where evidence limits Matrix

- **RHO.** In Scott, 9 of 23 substitutions with high trafficking showed low signal. M3 error was 0.44945 versus 0.26860 of the mean in signal transfer. The WT and yeast vector controls do not calibrate the surface in human cells. [Audit of instruments](INSTRUMENTS.md).
- **Energy.** In Feng, anticipating ATP for the NAD+ ratio gave error of 0.73772 against 0.48774 of the constant. In four conditions of explanation, tissue ATP also lost to the constant reason when anticipating Arr3. The omission of a condition can reverse the comparison. These results limit the interpretation of the ATP chart.
- **Glie and function.** The published changes in markers do not resolve the distinction between preservation, cell destination and functional integration. In mission D there is no validated causal coupling between the three systems. [Analysis and units](EVIDENCE.md).
- **EPR.** Regional medians of IDUA come from four healthy donors. By increasing the coverage criterion, there are three pairs left and the direction of contrast changes. Both numbers are static and geometry is schematic. [Matrix Reading](MATRIX.md).

F1 identifies a synthetic scenario and F2 identifies the retrospective reanalysis of previously published measurements. Prospective prediction in an independent external sample, calibrated electrophysiology and clinical projections remain blocked. A bibliographic reference suggested by the agent still requires reading and quality evaluation.

## Checks and next steps

| Step | Status | Evidence |
|---|---|---|
| G0–G1 · Base, identity, queue and resume | PASS | Previous code preserved. [Executor interruption](../../tests/campaigns/restart.py) after three B assays, retake and reputation of the 30 assays with the same hash |
| G2–G3 · Instruments and measurement | PASS | Seven synthetic instruments, three file readers and ten blocked contracts. [Control tests](../../tests/campaigns/test_instruments.py) |
| G4 · Separation training and reservation, errors and abstention | PASS | [Tests of candidates](../../tests/campaigns/test_candidates.py) and [of the adaptive selection](../../tests/campaigns/test_runner.py) |
| G4 · Biological predictive validation | BLOCKED | There are no compatible controls and independent external observations for the intended targets |
| G5–G6 · Missions and interface | PASS | [Chromium](../../tests/campaigns/browser.py) in 1440 px with WebGL 2 and 390 px with 2D Canvas. No assay on physical iPhone |
| G7 · Reproduction | PASS | Clean copy on Linux x86_64, glibc 2.41, CPython 3.12.14, virtual environment without additional packages for numerical tests. Adaptive B hash `a361a9df05a858ea078c6c03bfc28039f93136bac763fc34482a44acd58e8737` |
| G8 · Separate technical review | PASS | Review by another agent. We corrected the adoption between versions, the comparison of different plans, the pause during synthesis and the removal of ZIP fields. [Regressions](../../tests/campaigns/test_regressions.py). Human scientific review remains pending |

**Research Priorities** according to the current gap and viability.

1. Check Chen's final Dataset S02 when authorized and available before testing Light in the reserved positions. Preserve Scott's negative result.
2. Browse ATP series, redox and function measured in the same biological unit and evaluate models with external sets reserved. Without this information, proceed only with sensitivity tests and numerical accuracy.
3. Seek joint observations of glial fate, survival and function to distinguish rival explanations. Keep marker results separate.
4. Require authorization and separation per person for any longitudinal extension of USH2A. Reevaluate IDUA by coverage in independent material before modeling a spatial distribution.

To reproduce the tests and explore results, see the [guide](README.md). Continuous services and restoration were checked locally. Activation on a dedicated server and domain TLS depend on the destination installation.
