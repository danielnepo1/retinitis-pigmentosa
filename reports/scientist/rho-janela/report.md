> English reading copy of the [sealed original](../../../manifests/matrix/studies/rho-janela/report.md). Translation does not amend the preregistration.

# rho-janela · PREREGISTERED

Computational research · Not for clinical use

Synthetic F1 · Limited to the registered scenario, time window and instruments. No biological calibration.

**CORROBORATED_IN_SILICO**

The effect exceeds the margin across scenarios and in the confidence interval. It outperforms the null model in held-out batches.

> A chaperone at intensity 0.8 applied from 1 to 3 τ increases the surface signal of mutant RHO by more than 0.06 a.u. relative to vehicle at 3 τ.

RHO trafficking to the cell surface at 3 τ. The threshold is a predicted increase of 0.06 a.u. relative to the negative control.

4 batches, 12 animals per arm, 2 readings per animal, channel and time point. Total of 36 simulated animals, 484 credits and 228 simulated operating minutes.

QC passed 4 of 4 checks. Groups unblinded after QC.

Evaluable animals by arm

- simulado · 12
- teste · 12
- veiculo · 12

Primary outcome readings

0 below detection · 0 missing · 72 valid · 0 saturated · 0 zero

Treatment minus sham with nominal 95% CI of 0.152000 to 0.202631 a.u.

Treatment minus negative control was 0.173833 a.u. with nominal 95% CI of 0.154583 to 0.196298 a.u..

Leave-one-batch-out MAE was 0.173833 a.u. for zero effect and 0.016222 a.u. for a constant effect.

| Scenario | Contrast range |
|---|---|
| Noise | 0.156023 to 0.191644 a.u. |
| Batches | 0.165778 to 0.178111 a.u. |
| Losses and censoring | 0.173833 to 0.173833 a.u. |

Next F1 study

Compare the null, constant and proportional predictions using new experimental units. Preregister before collecting measurements. Estimated gains rely on synthetic assumptions.

Across 60 designs, the highest estimated information gain was 1.5803 bits. [Check prediction and budget](../../../manifests/matrix/studies/rho-janela/proposal.json).

Next biological experiment to test or refute this prediction

Compare surface and total RHO by flow cytometry in independent samples. Measure function in parallel to distinguish trafficking from activity. Preregister the scale, biological time window and assay-specific margin. Compare intervention and control in new batches. A CI entirely beyond the margin in the direction of the predicted increase would support the prediction. A CI excluding that effect would refute it.

# SHA-256 audit trail

- Preregistration `b078f7a6b89d338c14000f966810ab2db6f455d0602e1d6069216daac739f6e5`
- Blinded run `4740bc52aa34d819c6281542904631818faae9a47a5deaa4959792196b1232a8`
- Evaluation `8272ab141ad4240f5031b793396b3fd5171c0ea087e89940371567dae815a9ad`
- Proposal `0fddd5169a4c682ce5efb7bac26ca8109c6b6a13e7b185432feeec1ef4ae9ccc`
