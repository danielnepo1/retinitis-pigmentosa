> English reading copy of the [sealed original](../../../manifests/matrix/studies/glia-cruzada/report.md). Translation does not amend the preregistration.

# glia-cruzada · PREREGISTERED

Computational research · Not for clinical use

Synthetic F1 · Limited to the registered scenario, time window and instruments. No biological calibration.

**REFUTED**

The confidence interval and sensitivity scenarios exclude the predicted minimum effect relative to the negative control.

> At 2 τ, a chaperone at intensity 0.7 also increases the glial marker by more than 0.08 a.u. relative to vehicle.

Glial marker fluorescence at 2 τ. The threshold is a predicted increase of 0.08 a.u. relative to the negative control.

4 batches, 12 animals per arm, 2 readings per animal, channel and time point. Total of 36 simulated animals, 1076 credits and 672 simulated operating minutes.

QC passed 8 of 8 checks. Groups unblinded after QC.

Evaluable animals by arm

- referencia · 12
- teste · 12
- veiculo · 12

Primary outcome readings

0 below detection · 0 missing · 72 valid · 0 saturated · 0 zero

Positive minus negative control with nominal 95% CI of 0.245035 to 0.287600 a.u.

Treatment minus negative control was 0.023250 a.u. with nominal 95% CI of 0.004908 to 0.041500 a.u..

Leave-one-batch-out MAE was 0.023250 a.u. for zero effect and 0.010778 a.u. for a constant effect.

| Scenario | Contrast range |
|---|---|
| Noise | 0.007538 to 0.038962 a.u. |
| Batches | 0.018889 to 0.026444 a.u. |
| Losses and censoring | 0.023250 to 0.023250 a.u. |

Next F1 study

Compare the null, constant and proportional predictions using new experimental units. Preregister before collecting measurements. Estimated gains rely on synthetic assumptions.

Across 36 designs, the highest estimated information gain was 1.1309 bits. [Check prediction and budget](../../../manifests/matrix/studies/glia-cruzada/proposal.json).

Next biological experiment to test or refute this prediction

Quantify glial marker immunofluorescence in independent organoids with blinded cell type annotation and a separate functional outcome. Preregister the scale, biological time window and assay-specific margin. Compare intervention and control in new batches. A CI entirely beyond the margin in the direction of the predicted increase would support the prediction. A CI excluding that effect would refute it.

# SHA-256 audit trail

- Preregistration `6f659c0d31401732c83c015371960d21a961e739a4042c82b8623fe7e596442e`
- Blinded run `7aa8ce7a2b9e39663a22dfef92906ccf9e01482b71284c1a0ad391607543fa84`
- Evaluation `f8b03f1e434bc60c84a046c06900e97667839fa4d1ed88c92bd740886131bc32`
- Proposal `58f89460e667986f6c33b74ba16219c9cdc8697ae44b8d01a8b7719fb75f78b7`
