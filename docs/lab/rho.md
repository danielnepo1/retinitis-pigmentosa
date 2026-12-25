# A • Rhodopsin, trafficking and function

**Exploring scope.** The primary question of [frozen protocol](../phase4/PROTOCOLS/RHO.md) is to include trafficking reduces Light's forecast error in new positions. The test remains **locked** until you get the final Chen Dataset S02 and check version, references, scales, controls and filters. Dark and abundance are secondary. There are no Chen scores on this run.

## Evidence and observation

The [adapter](../../retina_lab/adapters/rho.py) use the versioned extractions [Scott S2](../../manifests/phase5_ext/rho_s2.csv), [thesis, chap. 5](../../manifests/phase5_ext/rho_colonies.csv) and [Manian](../../manifests/phase5_ext/rho_manian.csv). See [sources, controls and limitations](../phase5/continuation/RHO.md) and [local protocol](../phase5/continuation/PROTOCOLS/CLINICAL_RHO.md). The yeast reporter's readings in light are normalized by WT. T represents baseline compound trafficking in HEK293T, conferred by substitution in Phase 4 matrix (P08100). The total abundance, active fraction and coupling are not separately identifiable by this pair of measurements. The assays don't quantify vision.

The descriptive contrast between average trafficking alleles RP and Phase reference 3 was 0.435 before 0.984. Phase 4 Separating background and detour raised the MAE of surface of 0.1081 for 0.1096 in log10. Na [Phase 5 transfer](../phase5/PROTOCOLS/RHO.md), add the response to YC-001 raised the MAE from 0.3998 to 0.4213 in +Ret/Apo surface log2. The nominal 95% CI of gain, from −0.0459 to 0.0020, includes zero. These are historical results read from derivatives, without further adjustments. The OCT-980 response is blocked.

## Play with Scott

Among 34 directed substitutions, 23 have T ≥ 0.70 and nine of these have signal below 0.70. There are counter-examples of the mandatory agreement in this panel. Five persist in [later verification](../phase5/continuation/PROTOCOLS/RHO_SENSITIVITY.md) with T − 1.96 EP ≥ 0.70 and CI plus semiamplitude below 0.70. This verification presupposes normal approximation to T and does not correct multiplicity.

The M0 forecast is the training medium. T uses univariate ridge regression with free intercept. With standardized trafficking in training, the coefficient is................................................................................................................... We both recalculated by retaining entire positions or segments. B brings together topology, chemistry and identity. M3 adds T to B. We reused the [frozen forecasts](../../results/phase5_ext/rho/predictions.csv) of these two models and checked M0 and T with absolute tolerance 10⁻⁸. We calculated the waste observed less predicted and MAE with the same weight for each position.

| Cut | Positions | MAE M0 | T | B | M3 |
|---|---:|---:|---:|---:|---:|
| Directed by position | 33 | 0.488 | 0.307 | 0.499 | 0.428 |
| Directed by Segment | 33 | 0.503 | 0.304 | 0.547 | 0.517 |
| Transfer to colonies | 20 | 0.269 | 0.277 | 0.492 | 0.449 |
| Same test with discounted background | 20 | 0.288 | 0.327 | 0.521 | 0.496 |

In the directed, T reduces the error against the mean by 0.181, nominal CI by 95% [0.090, 0.265]. B − M3 is positive direction also per segment, but failure in the lower limit requirement positive per position [−0.037, 0.174]. The [archived intervals](../../results/phase5_ext/rho/gains.csv) use 10.000 position resamples, PCG64 4701, with fixed forecasts. They do not cover all the uncertainty of the adjustment.

In transference, training only uses the directed one. The test excludes shared positions. The sign of each exchange is the median per table divided by the median of the plasmid WT, followed by the median between tables. Sensitivity subtracts the empty vector from both terms before division. The same cases remain one sample. Mixtures are excluded. Control, coverage, uniqueness or numerical divergences interrupt execution. M3 missed more than the mean on both scales. Selection, shared platform and differences between panels prevent the statement of external generalization.
