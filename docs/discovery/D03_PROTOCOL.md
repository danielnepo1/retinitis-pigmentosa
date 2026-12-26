# D03 · RNA within captured photoreceptor classes

**Exploratory F2, Q08.** No clinical observations, held-out target, intervention or test of D02.
The article, GEO metadata, matrix layout, feature availability and barcode suffixes were already known.
These choices are recorded locally before aggregating the expression values, without an external time stamp.
They do not constitute a prospective registration. Do not tune them on the results.

## Observation

Use [GSE183206](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183206),
[PMID 35413909](https://pubmed.ncbi.nlm.nih.gov/35413909/), [full methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9006580/).
At P21 compare rd10 with wild type (WT). Both retinas were pooled per mouse.
There is one male and one female per group. Biological n is two per group, regardless of barcode count.
The published Cell Ranger aggregate is filtered and depth adjusted. OCT on separate littermates cannot
supply paired cell counts. Never substitute capture fractions, bulk RNA or OCT thickness for those counts.

Require four GEO titles rd10_m, rd10_f, wt_m, wt_f in that order (GSM5553304 through GSM5553307),
consistent genotypes, ages, retina and unique numeric tags 1 through 4. Accept the metadata spelling
`_n` for matrix suffix `-n` only under this explicit correspondence. Fail closed on malformed, absent
or repeated barcodes, absent groups, incorrect feature types, ambiguous required genes or invalid counts.

## Selection without outcome genes

For each barcode, a vote requires at least one UMI. Rod candidates need two votes among Nrl,
Nr2e3 and Gngt1. Cone candidates need two among Arr3, Rxrg and the union of Opn1mw and Opn1sw
(one opsin vote at most). Abstain on both or neither. Keep a separate mixed category.
These are operational labels. The same markers can vary with disease and state.

Exclude all six outcome genes below from both the detected gene count and mitochondrial fraction
denominator. Use all mitochondrial genes with case-insensitive mt- prefix. Require at least 200
other detected genes and at most 10% mitochondrial UMIs. For each class require at least 20
retained cells in **each** animal and positive pooled counts for each of its three genes in every
animal. This is a technical floor. If a floor fails, report the affected class as unavailable with
a reason. Do not drop animals, add pseudocounts, impute or compute a difference with a missing class.

## Estimand

Within each animal and assigned class pool UMI counts. For each outcome gene take log₂ of
one million times its pooled count divided by **all** gene expression UMIs in that pool.
Average the three log values for rods (Gnat1, Cnga1, Pde6a) or cones (Gnat2, Cnga3, Pde6c).
For each class and gene report the rd10 mean minus the WT mean, weighting animals equally.
Also report the rod contrast minus the cone contrast. This comparison does not reconstruct D01.

For each class report only a categorical check of the two same-sex differences (both negative,
both positive, discordant or includes a tie). A direction is robust under these checks only when
the primary estimate, both differences, the following three one-change sensitivities and all
three leave-one-gene-out primary estimates have the same strict sign. Any missing check prevents
that label. There is no threshold for biological importance. Do not compute population confidence
intervals or p-values from cells. Publish group summaries only. No per-mouse values or barcodes.

1. Strict QC uses at least 500 other genes, at most 5% mitochondrial UMIs and a 50-cell floor.
2. Alternative assignment keeps primary unambiguous candidates only, requiring Gngt1 for rods
   and both Arr3 and an opsin vote for cones. Keep primary QC.
3. Alternative scaling divides by pooled UMIs excluding the six outcomes. Keep primary assignment and QC.

The working expectation is lower relative rod RNA in rd10. Cone direction is open.
A nonnegative rod contrast conflicts with that directional expectation in these captured cells.
Any sensitivity disagreement limits interpretation. Neither outcome establishes absolute RNA per cell,
within-cell longitudinal change or a mechanism. Selective loss, survivor mixture, depth, ambient RNA,
doublets, dissociation and label drift can all change the estimand. Follow up with independent,
matched regional counts, cell-resolved RNA and repeatability measurements before testing D02.
