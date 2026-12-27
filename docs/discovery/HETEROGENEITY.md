# D01-E1 · Do the marker families move together?

## Exploratory protocol

**F2, post hoc.** The [D01 result](RESULT.md) and leave-one-family results were open when we chose this question. The individual family shifts at P18 and P24 can already be recovered as three times the full shift minus twice the shift with that family omitted. The apparently smaller Gnat deficit at P18 motivated the contrast below. This plan precedes the new resampling analysis only. There is no new holdout. D01 retains its original verdict. D02 still needs independent cell counts.

1. Use the original [D01 cohorts and exclusions](PROTOCOL.md), [source checksums](REVIEW.md) and [reader](../../retina_discovery/extract.py). Each library contributes a vector of log₂ raw count ratios in this order, Gnat1/Gnat2, Cnga1/Cnga3 and Pde6a/Pde6c. Retain only aggregate output.
2. Compute H = Gnat − (Cnga + Pde6)/2 per library. Compare mean mutant minus mean WT at rd10 P24, P23H P18 and P23H P12. Subtract P12 from P18 for a cross-sectional difference of contrasts. Report all family shifts alongside each H contrast in log₂ units. Positive H contrasts indicate a more positive or less negative change in the Gnat ratio relative to the mean of the other two.
3. Resample libraries with replacement in each arm at its observed size. Preserve the entire marker vector in every draw. Use NumPy PCG64, seed 4702, 10,000 draws per arm in [D01 order](../../retina_discovery/transfer.py), WT then mutant at P24, P18 and P12. Use the same draws for the age contrast. Report the linear 2.5th and 97.5th percentiles for H. These nominal intervals condition on exchangeable libraries and omit selection and multiplicity uncertainty.
4. Recompute each H contrast dropping one contributing library at a time. Record the extremes. Separately omit D2 and D3 together at P18, whose apparent run/lane suffix `23CT7NLT4_L4` occurs only in mutants there, and repeat the age difference. Retain every WT library. This [header-based check](REVIEW.md) cannot establish or eliminate batch effects.
5. Flag the sign as stable only when both interval endpoints, both deletion extremes and the suffix check where applicable all lie strictly on the same side of zero as the point estimate. A flag describes sensitivity in these libraries. It confers no formal statistical verdict, causal identification or validation.

A common additive change to all three log ratios cancels from H. This includes a pure rod/cone number shift **if** markers are cell-specific and per-cell expression and measurement factors stay constant. Nonzero H can also arise from mixed cell sources, changing subtype composition, gene-specific capture or regulation in either class. Zero H allows opposite shifts in Cnga and Pde6. H alone cannot distinguish equal family changes from offsetting differences.

## Results

At P23H P18, all three ratios fell. Gnat1/Gnat2 fell less than the other two. The H contrast stayed positive under the specified checks. At P12, rd10 P24 and for the P18 minus P12 difference, the nominal intervals included zero. The P18 observation alone does not demonstrate a change with age.

| Contrast | Gnat | Cnga | Pde6 | H | Nominal 95% interval for H | Omit one library, H range | Omit suffix, H |
|---|---:|---:|---:|---:|---:|---:|---:|
| rd10 P24 | −2.3594 | −2.3875 | −2.1271 | −0.1021 | −0.2563 to +0.1229 | −0.2146 to −0.0421 | — |
| P23H P18 | −0.0962 | −0.3891 | −0.3424 | +0.2695 | +0.1730 to +0.3557 | +0.2459 to +0.3021 | +0.2249 |
| P23H P12 | +0.2172 | −0.0674 | +0.1921 | +0.1548 | −0.0612 to +0.3876 | +0.0580 to +0.2334 | — |
| P23H P18 minus P12 | −0.3134 | −0.3217 | −0.5345 | +0.1147 | −0.1421 to +0.3498 | +0.0361 to +0.2115 | +0.0701 |

The P18 contrast suggests checking the assumption of a uniform family shift. A smaller fall in the ratio could reflect a relative increase of rod Gnat1 **or** a relative decrease of cone Gnat2. Bulk RNA leaves those possibilities unresolved. The libraries lack a complete animal and litter key. Small arms limit the range of resampled outcomes. Genotype, stage, facility, read processing and annotation differ between studies. We cannot infer survival, cell-specific transcription, electrical response or a mechanism of visual loss from this comparison.

**Discriminating follow-up.** In new stage-matched tissue with animal identifiers and balanced processing, compare Gnat1 against Cnga1 and Pde6a within rods and Gnat2 against Cnga3 and Pde6c within cones. Compare the signed difference between those two cell-class contrasts with bulk H. If neither within-class contrast recurs with adequate precision, revisit marker specificity, cell mixtures and technical bias. Use separate measurements of regional rod and cone numbers for D02. Testing age dependence requires a direct age-by-genotype contrast with appropriate replication.

## Reproduction

Obtain the two public count archives linked in the [D01 source record](RESULT.md) outside the repository. In the project environment run

```sh
python -m retina_discovery explore D01-E1 --rd10 /external/rd10.csv.gz --p23h /external/p23h.txt.gz
```

[run](../../retina_discovery/heterogeneity.py) checks the compressed bytes and both extracted D01 panel digests before resampling. The [aggregate](../../manifests/discovery/heterogeneity.json) binds the D01 result, original sources and protocol text through the blank line preceding the Results heading. This local hash documents the method, without independent timing or custody. Offline `verify(result)` checks metadata, D01 arithmetic, consistency across ages, interval order and sign flags. Only raw replay can reproduce the resampling and omissions.

A second calculation on the same archives grouped headers by genotype and age, calculated each H as half the log₂ of a ratio of integer products, and resampled intact vectors before combining families. Point estimates, interval endpoints and omission summaries agreed within 10⁻¹² log₂ units. This is an arithmetic check by the same analyst. No new biological observations were collected.
