# Protocol H01 · exploratory metabolism

Defined after auditing historical results and reading sources, before executing the Phase 4 model. It's not pre-registration or blind analysis. No adjustment to humans.

Question: distinguishing substrate scarcity, redox limitation and utilization capacity in remaining cones. Primary sources: Xue et al. 2021 PMID33847261, Athanasiou et al. 2017 PMID28065882, Ozaki et al. 2020 PMID32312889; NCT05748873 is security record and does not provide effectiveness. RNA and network distance will not be treated as flow.

Models: M0 constant production of ATP, no carbon/redox states; M1 substrates with redox buffered; M2 redox with buffered precursor; M3 combination of substrates and redox; M4=M3 with modifiable use capacity. M4 is motivated by the need for LDHB and by the insufficiency of isolated mitochondrial improvement in Xue; it is not a mechanism identified as TXNIP.

Standard states: G glucose, L lactate, P precursor C3, C carbon C3 discharged, N NAD oxidized, H NAD reduced, A ATP and D ADP. Time in arbitrary unity tau. No conversion to mM, minutes, vision or survival. Reduced reactions: G+2N+2D→2P+2H+2A; L+N→P+H; P+H→L+N; P+H+yD→C+N+yA; A→D. Last oxidation is a lighted approach, not complete stoichiometry of the ATT/ETC. M1 eliminates N/H; M2 tampon P and records only redox/adenilate. Reactions limited by availability at each substep; maintain 2G+L+P+C and A+D, in addition to N+H in the explicit models. The initial reserves represent a closed bolus, not chronic in vivo supply.

Parameters and distributions are assumed, not estimated: G,L at 0.1–2; Ntotal at 0.2–2; oxidized fraction 0.2–0.9; vG,vL,vO at 0.1–1; demand at 0.05–0.5; y at 1–3; vR reversal at 0.01–0.2; K=0.3. Initial ATP 0.4; D=0.6; P=0.2. Uniform independent sampling PCG64 seed 20261224, n=256. All choices are stress tests. No physiological parameter is identifiable by these heterogeneous data.

Paired scenarios: null, duplicate substrate reserves, duplicate pool NAD, duplicate both, duplicate vL/vO capacity; evaluate final and ATP consumed accumulated in tau=4. Report quantiles 2.5/50/97.5, fractions of direction and paired interaction. Don't call Quantis a clinical I.C. Spearman's global sensitivity of independent inputs, without causal inference; reporting degenerations and comparison dt=0.02 versus0.01.

Separate synthetic diagnostic analysis: generate the final G/L grid, train linear regression in low G, retain G highs fully; compare M0 (mean training), linear rule of substrates and generating equation. It is a numerical extrapolation test under a known model, without biological validation. Add constant null and confirm that complexity does not gain artificially. Do not use RNA to calibrate.

Refutation: within the same species, genotype, age and preparation, measure glucose/lactate input/output together with isotope screening, calibrated NAD+/NADH, calibrated ATP/ADP and repeated cone function. Lack of functional rescue despite energy rescue refutes direct energy connection→function, not conservation. Compare lactate versus pyruvate ± LDHB reduction and respiratory capacity to separate M1/M3/M4. Do not establish a universal threshold or additional clinical benefit with the available data.

Operating limits: local standard library+NumPy/SciPy; only aggregated public sources, no paid/credit API, restricted data or costly processing. Do not alter historical. New isolated results and tests; commands and versions will be recorded in the manifest.
