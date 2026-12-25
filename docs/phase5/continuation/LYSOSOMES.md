# IDUA in the retinal pigment epithelium

**We detected nuclear RNA of IDUA in healthy RPE, with detection in both regions in 2 of 4 donors.** The result was below the previous criterion for reproducible detection in both regions. The submacular–temporal periphery contrast changed direction in the sensitivity analysis and remains indeterminate. The canine evidence of MPS I adds involvement of the internal retina, with the causal participation of the RPE still open. [Protocol](PROTOCOLS/LYSOSOMES.md) · [Numerical summary](../../../results/phase5_ext/lysosome/summary.csv)

## Nuclear RNA in healthy human RPE

We reviewed the eight RNA matrices from Mullin et al. in four donors with collection of submacular and peripheral temporal RPE. The source separated neural retina, RPE and choroid by dissection, and retained nuclei that passed through the RNA and ATAC array filters. We checked the library and region labels in each matrix and the 1,707 nuclei of figure 1D, of which 609 submacular and 1,098 peripheral. Each matrix has 36,601 columns of genes with unique symbols. We excluded the four metadata columns from the denominators. We use whole RNA counts and complete libraries by donor and region. [GSE220155](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220155) · [Mullin, methods and figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616710/)

| Gene | CPM median submacular | CPM peripheral median | Pairs with detection in both regions | Pairs with larger CPM submacular / peripheral / tie | Median paired log2 ratio |
|---|---:|---:|---:|---:|---:|
| IDUA | 19.50 | 42.18 | 2/4 | 2 / 2 / 0 | −2.585 |
| CLN3 | 26.80 | 18.01 | 3/4 | 1 / 2 / 1 | −0.071 |
| PPT1 | 7.49 | 15.88 | 3/4 | 1 / 2 / 1 | −0.418 |
| GUSB | 14.32 | 18.18 | 2/4 | 1 / 3 / 0 | −0.568 |
| HEXA | 34.12 | 52.46 | 3/4 | 1 / 2 / 1 | −0.302 |
| TPP1 | 36.80 | 36.93 | 3/4 | 2 / 1 / 1 | +0.080 |

The primary analysis uses ≥20 nuclei in each region of each donor. The contrast is the median across pairs of log2[(submacular CPM + 1)/(peripheral CPM + 1)]. The table shows regional median CPM. Among the four donors, the median fraction of nuclei with detectable IDUA was 0.94% in the macula and 2.86% in the periphery. When requiring ≥50 nuclei per region, three pairs were left, of which two had detection in both regions, and the median had increased to +0.824 log2. Reducing the pseudocount to 0.1 CPM with the four pairs increased the magnitude to −4.223 log2. Division 2/2 in the main cut-off, the abundance of zeros and the change in sign in sensitivity analysis weaken the hypothesis of a consistent regional bias of IDUA. CLN3, PPT1, HEXA and TPP1 had more pairs with detection in both regions than IDUA and GUSB in this capture. These data measure representation of nuclear RNA under the conditions of the study. [Contrasts](../../../results/phase5_ext/lysosome/contrasts.csv) · [Regional aggregates](../../../results/phase5_ext/lysosome/regions.csv)

RPE65, BEST1 and RLBP1 were detected in both regions in 4/4 pairs. The four RNA controls maintained the regional direction published, with higher WFDC1 and higher SULF1 in the macula and ELN and higher SLC4A5 in the periphery by the paired medians. ALDH1A3 had a median peripheral RNA greater in this cutout, with detection in both regions in 2/4. The regional result published for this gene is the accessibility of chromatin. RHO presented median detection fractions of 4.29% and 8.60% in the macula and periphery. With the 50-nucleus cutoff, the medians fell to 0.47% and 0.22%. Residual RNA of the neural retina is a possible explanation for the detection of RHO. The contrast of IDUA is sensitive to the composition of pairs and to capture, even with coherent identity controls and region. [Controls](../../../results/phase5_ext/lysosome/contrasts.csv) · [Mullin, Figures 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616710/)

## What the models show about the site of dysfunction

Nenninger et al. evaluated a systemic canine model of MPS I, with a single allele of severe loss of function in IDUA in the colony, in animals from 1.1 to 2.1 years. In the histology of 10 affected and 8 controls, they described rare inclusions in ganglion cells stained by Luxol fast blue, indirect indicator of ganglioside storage. In immunohistochemistry of six animals per group, the mean of the retinal area marked for LIMP2 was 5.932% in affected animals and 3.098% in controls, a difference of 2.834 percentage points. The marking focused mainly on the ganglion layer and inner plexiform layer. Quantification excluded the RPE. The authors did not observe injury of the RPE in the histology used. The cornea and pupil dilation limited fundoscopy, and there was no electroretinography. Topography supports the involvement of the internal retina in this systemic model, with insufficient sensitivity and chronology to judge a contribution of RPE in human hypomorphic genotypes. [Nenninger, methods and figures 5–6](https://pubmed.ncbi.nlm.nih.gov/36601751/)

In **CLN3**, Han et al. linked a change in sphingolipid metabolism in the RPE to the loss of photoreceptor outer segments in a human organoid-RPE model. They observed molecular and structural results that were consistent with minipig and donated eyes within the same line of investigation. In **PPT1**, deficient mice showed SQSTM1/p62 aggregates in the inner nuclear layer at 45 days, followed by multiclass loss at 240 days. Morphometry included six animals by age and genotype. The two models show distinct forms of lysosomal retinal impairment. Its mechanisms and progression were measured under changes in different genes and substrates. [Han](https://pubmed.ncbi.nlm.nih.gov/42647598/) · [Atiskova, figures 6–9](https://pmc.ncbi.nlm.nih.gov/articles/PMC6775149/)

In **IDUA**, the contrast in healthy tissue indicates where the transcript was observed. The hypomorphic clinical series establishes the context of residual deficiency and predominantly retinal presentation in a group recruited by RP. Dog pathology locates storage markers in a systemic model. Distinguishing RPE contribution and deficit in photoreceptors requires measuring IDUA activity, glycosaminoglycan storage and function of each tissue in the same informative model. Photoreceptor loss preceding a properly measured RPE defect or persisting after functional, RPE-specific correction would weaken the case for a dominant RPE role. Joint rescue of the RPE and the photoreceptor phenotype with correction restricted to the RPE, accompanied by measures of uptake of the enzyme by neighboring cells, would add discriminant evidence. [Lin](https://pubmed.ncbi.nlm.nih.gov/42838055/) · [Evidence Matrix](../../../results/phase5_ext/lysosome/functional.csv)

## Reproduce

Run the commands at the root of the repository with the Phase 5 environment.

```sh
../rp5-env/bin/python scripts/phase5_ext/lysosome_rpe.py --fetch
../rp5-env/bin/python scripts/phase5_ext/lysosome_rpe.py --cache ../scratch/liso
../rp5-env/bin/python -m unittest discover -s tests/phase5_ext -p 'test_lysosome*.py'
```

Execution uses the 42,024,960-byte TAR file and validates size and SHA-256 against the manifest. Option `--fetch` downloads the pinned version if it is absent. With the TAR in the cache, the execution is offline. The reading took about 5 seconds, with a peak of 28 MiB of memory and financial cost of BRL 0. One re-execution in another folder produced identical CSV and an independent calculation in NumPy checked the total nuclei and the three IDUA contrasts. The regional totals of nuclei appear only in the main section, because the difference between the totals of the two cutouts would reveal the count of the excluded pair. [Code](../../../scripts/phase5_ext/lysosome_rpe.py) · [Provenance and licenses](../../../manifests/phase5_ext/lysosome_sources.csv)
