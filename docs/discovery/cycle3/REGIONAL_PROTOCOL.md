# C3-R1 v1 · Reference geometry and marker heterogeneity

Local plan, 2026-12-28 UTC on baa4b3947c3aba157a94c667d43bb94c0d861bdf. Exploratory F2 only.
The requester supplied the expected P21 means, sample counts and span. We inspected SOFT, CSV header,
feature identifiers and a row preview before this specification. No unexposed test, independent time
stamp or animal key. This plan precedes computing the extra opsin strata and deletion results locally.

1. Use GEO GSE203481 family SOFT and the counts per million (CPM) CSV. Match unique control
   single-cone titles to columns and cross-check age P21, tissue (inferior/superior), strain C57BL/6,
   genotype Trb2Cre-het:Ai6, platform and SMART-Seq v4 RNA. Reject incomplete joins, ambiguous genes,
   negative, missing or nonfinite required values. No selection by expression. Check mouse gene IDs
   14686, 12790, 110855 (Gnat2, Cnga3, Pde6c), 14539, 12057 (Opn1mw, Opn1sw).
2. Retain zeros. Form arithmetic means of CPM by region with equal cell weights. For positive pooled
   means g,c,p evaluate log₂(g) − (log₂(c)+log₂(p))/2 on the line from inferior to superior.
   Compare endpoints and any internal derivative root. Check against a direct ratio on 100,001 grid
   points including both endpoints. Compare span with absolute D03-E1 cone S for scale only.
3. Sensitivity to single captures. Recompute the two-region span omitting each cell in turn.
   Report only its range. No resampling for population inference.
4. Additional exploratory stress test. Within each region rank cells by Opn1mw/(Opn1mw+Opn1sw)
   and split into equally sized halves. Abstain on undefined fractions, a tied boundary, uneven split
   or nonpositive pooled outcome. Use all convex mixtures of these four means, even extreme weights,
   checking every pairwise segment. These are operational opsin strata. Neither stable subtypes nor
   diseased profiles are observed. Compare the attainable span with the two-region result. Do not
   retune strata or use them to infer actual sample proportions.
5. No animal-level intervals, calibrated cross-platform ratio, disease inference, power or F3 claim.
   Report discrepancies. No imputation. Preserve both cohorts as exposed.
