# How many independent groups are planning?

The [utility](../../retina_matrix/power.py) estimates by simulation the probability of the lower limit of the confidence interval of 95% of the gain in absolute average error (MAE) exceed a pre-restricted margin. **The question only covers the criterion of gain.** The other criteria of [validation](VALIDATION.md), as maximum absolute error acceptable, width, coverage and abstention, may require larger samples.

## Prepare the pilot

Use out-of-fit forecasts on development data without checking the confirmation booking. Compare candidate and reference exactly in the same eligible observations. Calculate the MAE of each method within each group. The column `group` must identify an independent unit per line using opaque codes. If unity is the person, keep an eye and visit in the same group. If the relevant dependency is in the batch, review the planning unit and evaluation protocol.

The UTF-8 CSV uses decimal point, comma as separator and the exact example header. In `partition`, use `pilot` for the development pilot, or `synthetic` for an artificial exercise. Do not include personal information. The reader refuses test partitions, duplicate groups, different units, invalid values, less than two groups and null dispersion of differences. It is up to the custodian to verify the origin and independence of the matter.

## Reproducible synthetic example

At the project root, run in Bash with Matrix dependencies installed. The six groups and values in pixels are invented. The 0.05 px margin and the 0.12 px effect serve only the example.

~~~bash
PILOT=$(mktemp)
cat > "$PILOT" <<'CSV'
partition,unit,group,reference_mae,candidate_mae
synthetic,px,demo-0,1,1.1
synthetic,px,demo-1,1,0.8
synthetic,px,demo-2,1,0.8
synthetic,px,demo-3,1,1
synthetic,px,demo-4,1,0.9
synthetic,px,demo-5,1,1.15
CSV
python -m retina_matrix.power "$PILOT" --effect 0.12 --margin 0.05 \
  --sizes 12 24 48 96 --target 0.80 --simulations 2000 --seed 3049
python -m unittest discover -s tests/matrix -p test_power.py -v
~~~

| Evaluable groups | Simulated power | Simultaneous CI of Monte Carlo | Pass when the real gain is equal to the margin |
|---:|---:|---:|---:|
| 12 | 37.95% | 34.99% to 40.97% | 3.50% |
| 24 | 63.20% | 60.19% to 66.14% | 3.70% |
| 48 | 90.10% | 88.14% to 91.84% | 2.90% |
| 96 | 99.60% | 99.04% to 99.89% | 2.45% |

In the example, `first_power_size` Yeah. **48** because this is the first grid size whose lower power limit reaches 80%. The field stays `null` If no size meets the goal. It does not identify the minimum between missing grid values and ignores other release criteria. For 24 groups, the lower limit of the margin pass rate exceeds 2.5%, a warning of possible excess of false positives.

## How the simulation works

1. For each group, calculate the paired difference `d = reference_mae − candidate_mae`. Positive gain favors the candidate. Each group is given the same weight. The program informs mean and sampling standard deviation of the differences of the pilot.
2. With `m` groups in pilot, form residuals `(d − mean) × √(m / (m − 1))`. The factor reproduces, in the empirical distribution resampled, the pilot's sample variance. The expected effect is an explicit hypothesis independent of the mean observed. Justify it with previous evidence and choose a non-negative margin based on repeatability and scientific relevance. The effect is greater than the margin, both in the unit of the MAE.
3. For each size `n`, simulate studies by drawing lots with replacement of `n` waste. The outer seed combines `--seed` and `n`. Add the expected effect in a scenario and the margin itself in the control scenario. Both scenarios use the same raffle.
4. In each study, use 2,000 paired resamples per group, with a fixed seed 3001, as in the evaluator. The algorithm uses draw counts to calculate the averages. Adding a constant displaces the percentile by the same value. The criterion approval requires that the 2.5% percentile of the mean gain be **strictly larger** That's the margin.
5. The fraction of studies that pass estimates the power in `power` and the zero limit rate of passage in `at_margin`. For the two rates of all sizes, `mc_ci95` uses exact binomial Clopper–Pearson intervals with Bonferroni adjustment. To `k` sizes, each tail receives `0.05 / (4k)`. The simultaneous coverage of Monte Carlo is at least 95% for the fixed grid.
6. The field `excess_at_margin` signal when the lower limit of the rate in the margin exceeds the nominal 2.5% of the upper tail. Examine this alert before choosing size. The absence of alert does not prove error control in real data.

## Use and limits

- Report on `--sizes` a grid of 2 a 5.000 evaluable groups per study. The ceiling limits the memory of the resample matrix. The default values are 2.000 studies by size, seed 3049 and meta 0.80. Increase `--simulations` to reduce the numerical error, especially near the goal.
- The JSON output records the SHA-256 of the CSV, parameters and aggregate statistics. Preserve the pilot and justifications in private. The utility does not consult the reserve bank, does not train models and does not publish results.
- The Monte Carlo range describes the accuracy of the pilot-conditioned simulation. A small pilot may omit tails or critical subgroups. The method presupposes independence, transportable dispersion and a change in location of differences. It does not simulate change of apparatus, adjustment of the candidate, losses, censorship or correlation between units.
- Plan plausible scenarios of effect and variability before the study. Also measure expected losses, training and calibration separately. Replications of the same unit and additional simulations do not create new people or animals.
