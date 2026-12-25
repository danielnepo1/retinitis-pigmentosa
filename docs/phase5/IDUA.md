# IDUA · where the protein measure loses information

**A catalytically competent protein can coexist with abnormal transcript processing.** In the Lin series, c.298A>G illustrates the loss of information by examining only the product of a coding sequence. The additional test of this phase investigated a distinct explanation for the vulnerability of the retina, the preferential expression in healthy human photoreceptors. The preference was not consistent in the rods. [Protocol](PROTOCOLS/IDUA.md) · [Lin, full text and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC13856387/)

## Curated and verifiable disagreements

IDUA was absent from the 96 atlas genes. A [extension](../../mutation-atlas/phase5-extension.csv) registers association of RP hypomorphic biallelic genotypes with variable systemic spectrum. The totals of the historical extraction of ClinVar continue 96 genes, 73 in the strict filter and 480 pairs. Inserting IDUA in this denominator would require repeating the collection with historical filters. [Ensembl](https://www.ensembl.org/Homo_sapiens/Gene/Summary?g=ENSG00000127415)

The series brings together 14 people from 12 families recruited by the ocular manifestation. **Seven out of nine with comprehensive systemic research** they did not have MPS I-compatible signals in the last evaluation. Separately, nine had a dosage in leukocytes with reduced and detectable activity. The denominators do not allow themselves to assume the same people. Ophthalmologic selection, age and duration of follow-up limit the interpretation of retinal isolation. The study does not estimate penetration.

A [submatrix of 14 alleles](../../results/phase5/idua/variants.csv) covers the 12 variants of the series and two comparators of Table 2. The phenotypic context is from the biallelic series. Empty cell means missing data, without quantification or with doubtful identity. Relative specific activity (RSA) is relative activity divided by relative abundance in HEK293 cells without endogenous IDUA. Figure 2A shows means of ARS and 2B presents a representative blot. We did not multiply these two columns to infer individual activity. The S4 supplement shows three sets for six constructions.

| Observation | Consequence to the hypothesis |
|---|---|
| Arg100Gly has RSA 133.36% of WT in the coding system. The figure re-use Yu's assay. | This result does not solve the processing of RNA precursor. In the blood, long allele reading revealed a predominance of exon 2 jump and only about 1.3% of confirmed canonical readings. The fraction derives from an amplicon assay in a source, without equivalent estimate for the retina. |
| Asp349Tyr has an abundance of 71% in the blot, with processing similar to WT and undetectable activity in the assay. Arg383His has 23% abundance and RSA of 0.60%. | Abundance and specific activity measure different limitations. Cellular and leukocyte values have different units and denominators. |
| Gly197Ala has RSA near the WT, with only predicted splicing change. | You're a candidate for RNA processing. The specific hypothesis weakens if the endogenous transcript is normally processed in an informative context. |
| The discussion includes Pro533Gln among the low RSA variants. Figure 2A shows Pro533Arg. Yu table 1 links 0.65% to c.1598C>G, while the series describes c.1598C>A. | We kept the estimate blank for Gln. Assign the value of the Arg variant to the series would mix alleles. |

Yu's table already identified a possible splicing change in Arg100Gly. The additional evidence of Lin is the analysis of the transcript, with authors and partially shared measurements. The public record ClinVar VCV002058952 refers to MPS I and registered uncertain meaning, an evaluation of 12/15/2025. The classification of the publication for the investigated phenotype and this form have different scopes and dates. The population frequency indicated by Lin uses gnomAD v4. We do not infer segregation, penetrance or clinical reclassification from frequency or from a limit of ARS. [Yu, table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11659309/) · [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/variation/2058952/) · [Lin](https://pubmed.ncbi.nlm.nih.gov/42838055/)

## New contrast by donor

We reprocessed seven CELLxGENE matrices of healthy human retina, 105,073 Cells total, three donors in Menon and seven in Yan. We checked the hashes, the symbol and the Ensembl identifier, the integrality of the IMUs and the identity of the classes. We add scores by donor and class using the full library. Paired comparison is the median log2 [(CPM class + 1)/(CPM bipolar + 1)) among eligible donors without cell testing. Bipolar class is a close reference to the circuit. [Files](../../gene-expression/matrices.csv) · [Menon](https://pubmed.ncbi.nlm.nih.gov/31653841/) · [Yan](https://pubmed.ncbi.nlm.nih.gov/32555229/)

| Study · at least 20 cells per class | Rods | Cones |
|---|---|---|
| Menon | −0.117, 1/3 above bipolar | +1.158, 2/3 above |
| Yan | 0.000, 3/7 up and a pair of zeros | +0.289, 3/6 above |

![Median, IDUA amplitudes and pairs](../../results/phase5/idua/by_class.png)

With 50 cells, the estimated rod changes to +0.082 in Yan, with five pairs. In the periphery, both medians of rod are negative with the initial filter, but there are two pairs left in Yan and less than two with the stricter filter. RHO was higher in rod and ARR3 in cones compared to bipolars in all eligible pairs in the main cut. ARR3 was also high in rodes against bipolars. Contamination, capture, annotation and expression in other classes are alternatives. [Full Contrasts](../../results/phase5/idua/contrasts.csv) · [Expression and detection](../../results/phase5/idua/classes.csv)

IDUA is rare. The median of cell detection in rod was 0.31% in Menon and 0% in Yan. In Yan, microglia and astrocytes presented medians of 6.15 and 5.17 CPM. Menon's microglia support was insufficient. Yan libraries include cellular selection and distinct versions of 10x chemistry. Donor pairing does not eliminate this bias. Atlases do not directly test the pigment epithelium (RPE), the load of glycosaminoglycans or the activity of the enzyme. High or low expression isolated is insufficient to order vulnerability.

## Where to test selectivity

Cases published outside the series describe RP pericentric with MPS I attenuated and retinal compromise without corneal opacity. The possibility of overlapping prevents the denominator from expanding. A murine model of MPS I shows progressive loss of photoreceptors and corneal changes. Convergence supports retinal involvement, with insufficient evidence of permanent selectivity. [Chattannavar](https://pubmed.ncbi.nlm.nih.gov/42161901/) · [Miltich · PMID 42246377](https://doi.org/10.1080/13816810.2026.2684736) · [Gonzalez · PMID 31925897](https://doi.org/10.1111/ceo.13713)

CLN3 offers a concurrent hypothesis of photoreceptor loss mediated in part by the RPE. In PPT1 there is damage in multiple classes. For IDUA, comparing allelic processing, active enzyme, substrate load and function in photoreceptors and RPE of comparable origin would distinguish intrinsic dependence from a deficiency of the supporting tissue. The related CLN3 models count as a line of work for this extrapolation. [Lysosome matrix](../../results/phase5/idua/comparators.csv) · [Han 2024 · PMID 39535788](https://doi.org/10.1167/iovs.65.13.23) · [Han 2026 · PMID 42647598](https://doi.org/10.1126/scitranslmed.ady7616) · [Atiskova · PMID 31578378](https://doi.org/10.1038/s41598-019-50726-8)
