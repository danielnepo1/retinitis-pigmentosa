# H01 · metabolism: conditional hypothesis test

**Sources support investigating energy availability and use, but do not identify a universal metabolic threshold or additional clinical benefit.** The new model is a standard computational experiment. No simulated value is concentration in cones, duration of human effect or visual gain.

[Frozen Protocol](PROTOCOLS/METABOLISM.md) · [Code](../../scripts/phase4/metabolism.py) · [Results](../../results/phase4/metabolism/) · [Provenity](../../manifests/phase4/metabolism_sources.csv)

## Audit and reassessment

README, method, scripts and tables of `simulations/`, `mathematical-patterns/networks/` and `negative-results/`; the historical remains unchanged. In Phase 3, H01 assumes substrate substitutability by construction. Gain falls when demanding both; H01 + H03 changes interaction according to the chosen dependence. Monte Carlo of arbitrary parameters measures dependence on equations, not frequency of response in patients.

M04 did not measure metabolism. A step rule fitted to five PDE6B contrasts performed poorly on the other four RP2/PRPF31 contrasts (MAE 0.609 versus 0.564 for the mean). PDE6B has one culture per group and time point. Control ages differ slightly and references overlap. These data supply neither repeated measurements of the same cones nor patient replicates. Reversal after omitting HK2 highlights instability. Aggregate RNA cannot estimate flux, ATP or cell loss.

M05 does not provide kinetic information: none of the 24 clinical associations had q < 0.05, the M04 association depends on the cut 400/700 and the H01 index omites LDHB and NXNL1. Ridge per omitted gene is internal validation in a publication with 12 groups; it is neither independent validation nor estimates metabolic effect. The positive visual control tests known clustering. Low replication and negatives remain part of the conclusion.

## Direct sources and comparability

| Source | Species, tissue, time, genotype, intervention | What's the measure? | Lacuna and negative |
|---|---|---|---|
| Xue (2021), PMID 33847261 | Mouse; cones P20 rd1/Pde6b in explanation; AAV at birth; incubation of 12 min | PercevalHR ATP:standard fluorescent ADP; iGlucoSnFR; media with approximately 15 mM glucose, 20 mM lactate or 10/20 mM pyruvate | Without absolute ATP, calibrated NAD+/NADH or isotope flow; approximately three images per retina, without treating them as independent animals; metabolomic of non-reproductive cones |
| Xue (2021), other analyses | rd1 in P50, rd10 in P130 and Rho−/− in P150; Txnip and variants ± siLdhb | Cone survival and optomotor; energy reporter in another preparation/age | siLdhb removes increase ATP:ADP in lactate, not in pyruvate; Txnip reduces reporter in glucose-rich medium; LDHB isolated not saved; better mitochondria are not enough; ERG rd10 no effect; Rho−/ − in P240 no significant rescue |
| Ozaki (2020), PMID 32312889 | WT/Sarm1−/− Mouse; 50 μM CCCP explant for 24 h; Rho−/−Sarm1−/− in function analysis | NADH-FLIM in photoreceptor layer n = 4; ERG in distinct assay | NADH photons are not absolute concentration or NAD+/NADH ratio. Culture 661W for 24 h, n = 3, measures MTS/LDH cytotoxicity; LDH released does not measure lactate flow. Do not join with rd1 in P20 |
| Athanasiou (2017), PMID 28065882 | P23H rodent cells and models; P23H-1 treated rat P21–P35, ERG P36 | Trafficking rhodopsin, ERG, structure and death | Trafficking better coexisted with worse function and greater death. Do not transfer intermediate improvement for benefit; does not calibrate energy model |
| NCT05748873, PRODYGY | Humans; SPVN06 AAV-RdCVF-RdCVFL; phase 1/2; 33 effective participants; update on 15/05/2026 | Safety and tolerability in 12 months as primary outcome; planned secondary function | No resultsSection in the consulted copy. It does not equal Txnip assay or provides estimable effect |

Limited public search included PubMed `retinitis pigmentosa cone lactate glucose NAD ATP metabolic flux isotope tracer` (zero results; excessively restrictive expression), then `("retinitis pigmentosa"[Title/Abstract]) AND (metabolic flux OR isotope OR NAD OR lactate)` and sources previously cited by PMIDs 25957687, 32312889 and 33107823. It is neither systematic review nor evidence of a lack of data. PMID 25957687 describes RdCVF/BSG1/GLUT1 mechanism; no open integral text recovered here, no fees were extracted. PMID 33107823 treats NMNAT1/SARM1, with different model; it was not used as calibration.

**In the sources inspected, a set directly comparable with glucose, lactate, NAD+/NADH, ATP, flow and function measured together in the same units and times was not identified.** That's why there was no biological adjustment or holdout. No graphics were scanned or missing values were manufactured. The quantitative data published above are assay conditions, not adjusted parameters.

## States, equations and units

All states and parameters are normalized. G is glucose reserve; L lactate; P precursor C3; C carbon C3 discharged; N/H pools NAD oxidized/reduced; A/D ATP/ADP. Arbitrary tau time; do not convert tau to minutes/years or normalized to mM. Initial values: A = 0.4; D = 0.6; P = 0.2; N = N total × oxidized fraction; C = 0. No reserve represents human cell.

The reduced reactions are those of protocol. Rates per tau, with K = 0.3:

```text
jG = vG G/(K+G) D
jL = vL capacity L/(K+L)
jR = vR P H
jO = vO capacity D × P/(K+P) × H/(K+H)
jD = demand A
```

Each dt × j transfer is limited to the reagents available in order G → L → reversal → oxidation → demand. In M1 omit N/H factors/transfers; in M2 omit P and use only oxidation of the initial H with buffered precursor; M0 produces A at vO × D rate, with constant vO coefficient and variable D. Therefore, the flow varies with the availability of ADP; it is not a constant flow. This model does not explain carbon or redox. There is no intended carbon balance in M0/M2, as they are models with implicit reservoirs. In M1/M3/M4, `2G+L+P+C` is constant; in the explicit redox `N+H` is constant; `A+D=1` in everyone.

The aggregate reaction P + H + yD → C + N + yA represents redox recycling and energy production; **is not complete balance of electrons, protons, oxygen or ATT**. y is abstract yield from 1 to 3. It does not simulate NADase/SARM1, synthesis or break of NAD over time, compartments, anabolism, RPE/glia transport, pH control or visual function. Duplicate NAD means changing initial pool, not prescribing or modeling a specific molecular intervention.

M0 is the reference with constant production coefficient multiplied by the ADP reserve; M1 limits substrate; M2 limits pool redox; M3 combines both. M4 is the hypothesis of modifying capacity over the same equations M3. **M3 and M4 have the same equations and produce the same results when the capacity is equal.** M4 means the capacity disturbance, not an additional mechanism identified by the data. Duplicate capacity is indistinguishable from duplicating vL and vO: we do not add an artificially identified free parameter. The capacity scenario is used to compare availability and use; the Txnip signal is not adjusted by this duplication.

| Class | Content |
|---|---|
| Measurements in sources | Medium conditions, fluorescent reporters, functional counts and assays in specified preparations; not used as rates |
| Estimated here | Quantis, correlations and scenario/synthetic errors; no physiological estimate |
| Assumed | All initial states, rates, yields, saturations, independent distributions and disturbance amplitude; intervals at parameters.csv |
| Not identifiable with these sources | Metabolic rates of human cones, individual contribution of each track, separate capacity of vL/vO, energy ratio→survival/function, threshold or additional effect |

The closed bolus can exhaust and produce non-monotonic final relations. Carbon available does not guarantee higher final ATP in every scenario. This is the property of this closed system and the reading instant; it is not evidence of damage by retina substrates.

## Results and numerical robustness

Seed 20261224; 256 independent uniform draw; 4 tau horizon; dt = 0.02. In 25 model/scenario combinations, balances had a maximum error of 4.44×10−14 and no negative state. Refine dt to 0.01 changed A by 0.00266 and accumulated consumption by 0.00714. Validation covers conservation and integration, without validating physiology. Small differences close to zero require numerical caution.

In M3, median changes in final A relative to the same unperturbed draw were +0.00409 for doubling reserves, +0.02124 for doubling NAD, +0.04767 for both and +0.07217 for capacity. These values are fractions of an arbitrary pool. The paired interaction (combined − substrates − NAD + reference) had quantiles −0.00670, +0.00104 and +0.04550, spanning both signs. The quantiles reflect uncertainty in assumed inputs. They provide neither population confidence intervals nor a calibrated posterior.

Overall sensitivity of A final M3 by Spearman: demand, −0.659; vO, +0.443; Ntotal, +0.397; yield, +0.231. These indices depend on the intervals and independence chosen; they are neither variance decomposition nor Sobol analysis. Ten parameters and a final A produce local synthetic Jacobian of rank 1. This demonstrates that this observable is insufficient, not a complete assessment of identification with all states observed.

The synthetic diagnostic used 48 training points with G ≤ 1 and 48 held-out points with G > 1. MAE was 0.06418 for the training mean and 0.11277 for the linear substrate rule. The generating equation gave zero error by construction. **This cannot demonstrate mechanistic predictive superiority.** Under the constant null, mean and linear-rule errors were ≤1.12×10⁻¹⁶. Extrapolating the substrate relationship can perform worse than the simple reference even with a known generator. No RNA values entered this evaluation.

## Forecasts that may be countered

If the limitation is availability, raising substrate should increase energy flow under sufficient capacity/redox; if input increases without flow/ATP, M1 is insufficient. If it is pool redox, increasing precursor with limited NAD should not reproduce increasing pool available; measuring calibrated NAD+/NADH and flow separates these explanations. If lactate capacity is reduced, LDHB should block the lactate response, saving the response to pyruvate; both measuring with respiratory capacity distinguishes the supply block. These predictions are conditional on the context of living cones, not universal or clinical extrapolations.

The discriminant study should preserve species, tissue, age, genotype, medium, intervention and biological replica; pair energy and function in the same system and reserve an entire lineage/experiment before adjusting. Isotopic glucose/lactate, NAD+/NADH and ATP/ADP screening calibrated more cone function would be more informative than additional RNA. Failure to preserve functionally with energy improvement refutes the simple connection energy→function. The amount of replicas should come from the biological variability pilot, not from the image count.

## Reproduction and operating limits

```sh
python3 -m unittest discover -s tests/phase4 -p 'test_metabolism*.py' -v
python3 scripts/phase4/metabolism.py
```

Six unittest tests pass: limits/negativeness, balances, absence of production with zero rates, reduced models, equivalence capacity/rates, refinement and zero synthetic. The results tables have SHA-256 on the execution manifest. The source manifest records URL, UTC access date, license, external cache path and hash of the consulted material. Articles and snapshots remain in /workspace/scratch/metab, outside the repository. Sources collected by PubMed/PMC, EuropePMC and Public API ClinicalTrials.gov; no paid service or credit. An attempt at XML in elifesciences returned HTML and was discarded; EuropePMC for Xue had timeout, solved by PMC OAI with concatenation of snippets. A first execution generated CSV and failed to locate protocol after its folder change; the repeated execution with correct path was completed. No scripts or historical results have been changed. The model does not provide clinical advice.
