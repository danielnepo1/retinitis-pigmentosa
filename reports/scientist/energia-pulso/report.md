> English reading copy of the [sealed original](../../../manifests/matrix/studies/energia-pulso/report.md). Translation does not amend the preregistration.

# energia-pulso · PREREGISTERED

Computational research · Not for clinical use

Synthetic F1 · Limited to the registered scenario, time window and instruments. No biological calibration.

**INCONCLUSIVE**

The confidence interval and sensitivity scenarios do not reliably distinguish the effect from the margin.

> After stress at intensity 0.6 from 1 to 2 τ, the energy index at 3 τ remains more than 0.06 a.u. below control.

Relative energy index at 3 τ. The threshold is a predicted decrease of 0.06 a.u. relative to the negative control.

4 batches, 12 animals per arm, 2 readings per animal, channel and time point. Total of 24 simulated animals, 568 credits and 348 simulated operating minutes.

QC passed 4 of 4 checks. Groups unblinded after QC.

Evaluable animals by arm

- teste · 12
- veiculo · 12

Primary outcome readings

0 below detection · 3 missing · 45 valid · 0 saturated · 0 zero

Treatment minus negative control was -0.013500 a.u. with nominal 95% CI of -0.037302 to 0.006127 a.u..

Leave-one-batch-out MAE was 0.017167 a.u. for zero effect and 0.017444 a.u. for a constant effect.

| Scenario | Contrast range |
|---|---|
| Noise | -0.037552 to 0.010552 a.u. |
| Batches | -0.020444 to -0.004778 a.u. |
| Losses and censoring | -0.081500 to 0.043500 a.u. |

Next F1 study

Compare the null, constant and proportional predictions using new experimental units. Preregister before collecting measurements. Estimated gains rely on synthetic assumptions.

Across 76 designs, the highest estimated information gain was 1.0472 bits. [Check prediction and budget](../../../manifests/matrix/studies/energia-pulso/proposal.json).

Next biological experiment to test or refute this prediction

Track relative ATeam1.03 signal over time alongside an independent measure of energy status and a drift control. Fluorescence does not measure absolute ATP. Preregister the scale, biological time window and assay-specific margin. Compare intervention and control in new batches. A CI entirely beyond the margin in the direction of the predicted decrease would support the prediction. A CI excluding that effect would refute it.

# SHA-256 audit trail

- Preregistration `336da432b8f0deab37d7abcf95bd3e023d8d842773e6fb395f947c8cad23cae9`
- Blinded run `f9d5f23ba7ff58ee108aa968ec8453510bcf0d32e7a26adafa9653e535f866d1`
- Evaluation `39fd1a3040d63bdb91db86aee36b7f01a840d52c16be7212387a0a8c1ace7ec1`
- Proposal `d5e6de645eb5a3b1f9201b3774177dedd4074c3f86440d05dc69493a9dcf87f8`
