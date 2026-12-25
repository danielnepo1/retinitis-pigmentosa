# Glacial states and transcriptomic replication

In organoids RPGR, **the direction of CLRN1 is reversed between D150 and D200 in the groups classified as Müller glia**. The agreement between the two methods on which cells belong to these groups is low. In Lee's honey, **cycle and progenitor signatures dissociate** between the manipulation of Prox1 in the giliary lineage and conditional deletion in bipolar cells. The data support the investigation of the cellular state as a modifier. The need for a specific permissive state for functional regeneration remains open.

[Protocol prior to contrasts](PROTOCOLS/GLIA_RNA.md) · [Sources and rights](../../manifests/phase5/glia_sources.csv) · [Numerical entries](../../manifests/phase5/glia_inputs.csv) · [Results](../../results/phase5/glia/)

## 5F · What the RPGR object added

Li's deposit has two scripts, the dictionary and a single Seurat object, with no smaller annotated matrix in version 5. The publication refers to the SAR and Figshare. The ENA analysis report didn't bring a second matrix. An HTTP 1 MiB pilot confirmed gzip and sparse structure. We got the RDS of 1,480,039,867 bytes of public Figshare. We checked the MD5 from the warehouse, bd634e5a4efaf4d9b3627face45f93ce, and we registered SHA-256. A pilot in 1.000 cells RPGR-D40 It preceded the full extraction. For this gzip reader, even the numerical pilot must travel the blocks to the metadata. The complete file transfer occurred after the prefix test. Data under CC BY 4.0 according to DataCite v5, null license field on return Figshare. The article text has own license CC BY-NC-ND 4.0. [Li et al., PMID 39592612](https://pubmed.ncbi.nlm.nih.gov/39592612/) · [Deposit v5](https://doi.org/10.6084/m9.figshare.26240633.v5)

The original sparse RNA matrix comprised 31,815 genes, 65,101 cells and 226,382,241 positive entries. We checked barcode order and uniqueness, groups, days, annotations, doublet removal, UMIs and genes per cell against the dictionary and metadata. Group totals reproduce Table 2. The article reports 71,096 cells before filtering. The analysis retained 34,265 RPGR and 30,836 control cells. The eight libraries, **one per condition and day**, came from two non-isogenic lines. Disease, donor and cell line cannot be separated in these contrasts. Pooling two or three organoids per time point does not yield independent replicates. [ENA accessions and units](../../manifests/phase5/glia_rpgr_units.csv) · [Pilot](../../results/phase5/glia/rpgr_pilot.csv)

The original label is `ano`. The grouping code provided by the authors uses Harmony with the pathological group `Ct`. This can change the annotation when group and lineage coincide. The analysis uses the counts without Harmony transformation. The second method reproduces the [Phase 4 panel](../phase4/PROTOCOLS/RNA.md), without using CLRN1 or STAT3 in classification. In both analyses, we added by library and class, with the entire library of that class in the denominator. The reason is log2[(CPM affected + 1)/(CPM control + 1)]. We require ≥20 cells and ≥1 CPM in both libraries. The sign of a logarithm near zero is particularly fragile.

| RPGR Day | Müller by the published label, affected / control | CLRN1 published | CLRN1 panel | STAT3 published | STAT3 panel |
|---|---:|---:|---:|---:|---:|
| 40 | 39 / 55 | +2.623 | −0.094 | −0.794 | −0.373 |
| 90 | 96 / 20 | Under the floor | −0.851 | +0.554 | +0.382 |
| 150 | 23 / 121 | +1.396 | +0.698 | −1.769 | −0.495 |
| 200 | 1,633 / 158 | −3.045 | −1.639 | +0.048 | +0.053 |

![CLRN1 RNA per stage and STAT3 global contrast components](../../results/phase5/glia/rpgr.png)

**Exploratory diagnosis after contrasts.** We compare the cell to cell labels themselves by intersection on union. In D150 only 6/387 cells called Müller by some of the methods in the RPGR culture and 14/704 in the control received both labels. In D200 were 397/2.140 and 29/780. In addition, the published RPGR group of D150 contains only 10 IMU of CLRN1 in seven cells. The stability of direction in the last two days coexists with great uncertainty in cellular identity. Both methods use the same cells. The comparison is not independent replication. [Class overlay](../../results/phase5/glia/rpgr_overlap_exploratory.csv) · [Cellular and IMO counts, fractions](../../results/phase5/glia/organoids_pseudobulk.csv)

### The change in the set can hide opposite signals

Writing the total CPM as the sum of the CPM of each class multiplied by the fraction of IMU of this class, the affected difference less control is decomposed exactly into two plots for classes shared with ≥20 cells. The first multiplies the CPM mean between groups by variation of the fraction of UMI. The second multiplies the mean fraction of UMI by the variation in CPM intraclass. Small or absent groups on one side and non-classified cells enter two separate wastes. All genes contribute to the denominator and classes with low expression enter the accounting identity. The floor of expression regulates the interpretation of individual contrast. UMI fractions also depend on the content and capture of RNA.

| Pool Contrast | Composition, CPM | Intraclass, CPM | No class or cover, CPM | Total, CPM |
|---|---:|---:|---:|---:|
| RPGR D200, STAT3, published labels | +10.544 | −6.701 | −0.049 | +3.794 |
| RPGR D200, CLRN1, published labels | −0.907 | −6.139 | 0.000 | −7.046 |
| PRPF31 D285, CLRN1, Main Panel | −0.136 | +0.235 | +1.514 | +1.613 |

The overall increase in STAT3 in D200 is compatible with weighted average drop within the eligible classes. In PRPF31, the overall sign of CLRN1 depends mainly on the residue. The plots describe the observed mixtures and do not identify causes. [Balances of all genes](../../results/phase5/glia/organoids_composition.csv)

**Context comparison.** In the Müller groups of RPGR, LDHA drops from +1.211 in D150 to −2.356 in D200 by the published label and from +3.84 to −0.90 by the panel. In PRPF31 D285, LDHA and CLRN1 have negative contrasts in the panel, −1.15 and −0.329. Other signs differ. RLBP1 in D200 RPRG is negative and in D285 PRPF31 positive. TXNIP in D200 RPGR changes signal as noted. GFAP in the published D200 control is below 1 CPM. The GNAT1, PDE6B and SAG markers of RPGR rod have positive contrasts in D150 and D200. In PRPF31 D285, PDE6B and SAG have negative contrasts. GLUL, RLBP1 and GNAT1 participate in the panel classification. RNA of these genes does not identify metabolism, STAT3 activity, glial function, photoreceptor loss or degeneration alone. Uneven maturing is a concurrent explanation. [Contrasts and Eligibility](../../results/phase5/glia/organoids_contrasts.csv)

We reused the four PRPF31 matrices, checking exactly cells, counts and library of 533 common records of Phase 4. A pool by lineage and time prevents generalization. We kept them 20 columns RDH12 equals in 21,862 genes once, with the four columns AR extras. The CLRN1 signal is negative in RDH12 contrasts, with STAT3 divergence between A1 and A2. AD and its clippings A1/A2 overlap. The RDH12 bulk in VST does not identify the responsible class. D200 and D285 are relative final stages of these crops. The uniformity of CLRN1/STAT3 was contradicted in the descriptive set. [Map of eligible contrasts](../../results/phase5/glia/targets_between_studies.csv) · [Bellapianta et al.](https://pubmed.ncbi.nlm.nih.gov/41595581/) · [Duplication RDH12](../../results/phase4/rna/rdh12_duplicates.csv)

The search directed at PubMed for `(RPGR OR PRPF31 OR RDH12) AND retinal organoids AND (isogenic OR "single-cell" OR "single cell")` He's returned seven records. Wang reuses SRP535874, although he also has a clinical family. Sladen studies isogenic RPGR with opsin localization outcome. Georgiou evaluates PRPF31, with isogenic and proteomic control, including alterations in lysosomal and autophagic pathways. These sources do not offer a second equivalent comparison of CLRN1 and STAT3 in the four times and classes. The lysosomal pathway binding with IDUA is a hypothesis between mechanisms. [Wang](https://pubmed.ncbi.nlm.nih.gov/42306097/) · [Sladen](https://pubmed.ncbi.nlm.nih.gov/38339118/) · [Georgiou](https://pubmed.ncbi.nlm.nih.gov/35297555/)

## 5E · Prox1, lesion and cellular states

In [study by Lee et al.](https://pubmed.ncbi.nlm.nih.gov/40133314/), the protein can reach Müllerglia by intercellular transfer. Quantifying the Prox1 transcript in glia does not measure that transfer. We recover full text, supplement, [figure sheet](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937340.1/41467_2025_58290_MOESM4_ESM.xlsx), five SMART matrices of glial lineage and four 10x matrices of whole retina. These two experiments of the same article use different interventions and populations. The KAP240958 and KAP240959 accesses are study deposits, without additional counting. The acute exposure of mice to NUN injury is distinct from genetic degeneration in rd10 and Rp1.

In each design, we calculated the difference between groups four days after injury minus the corresponding difference without injury. They're cross-contrasts between libraries. In [GSE290470](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290470), we compared antibody block and control over cells of the Glast lineage marked and isolated. We gave weight equal to the two control files d4. In [GSE290239](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290239)We compared conditional deletion of Prox1 and control of the whole retina putativa glia. The markers and the two quality criteria are in the [protocol](PROTOCOLS/GLIA_RNA.md).

| Selection | Main / strict cycle, pp | Main / strict Progenitor, pp | Intersection of the two, main / strict, pp |
|---|---:|---:|---:|
| SMART, glial lineage | −0.354 / −1.379 | +4.037 / +6.942 | 0 / 0 |
| 10x, glia putativa | +3.321 / +6.248 | −4.323 / −0.846 | +0.279 / +0.815 |
| 10x, retina entire | +1.667 / +4.240 | −1.331 / +1.033 | +0.137 / +0.411 |

![Contrasts on the cycle and progenitor panels in both drawings](../../results/phase5/glia/prox1.png)

**Negative result from the primary test.** In the SMART line, the cycle contrast was below zero with each control d4 separately (−0.267 and −0.442 pp). Only 4/5.187 columns expressed two markers of the cycle panel simultaneously. The median genes detected range from 91 to 317. The strict filter preserves 41/1.058 in d0 control and 654/1.907 in anti-Prox1 d4. In the last group, 97 of 99 positive parent columns are also positive for support. The expression may reflect depth, mixed glial state and selective cell loss. The low detection power restricts the refutation to the RNA panel. The incorporation of EDU between days and RNA expression on the sampled day have different windows. [Coverage](../../results/phase5/glia/prox1_qc.csv) · [Profiles and numerators](../../results/phase5/glia/prox1_profiles.csv)

**Secondary comparison.** In 10x, 451/4.984 putativa glia cells in deletion and 224/3.933 in d4 control satisfy the rule of cycle. Of them, respectively 57 and 34 also satisfy the rule of parent. Support markers define the selection of glia 10x itself. You can lose the states that have already shut down those genes. The main contrasts of NFI and Notch have opposite directions in both methods. The Hippo panel is positive in both (+)1.156 pp in SMART e +2.238 pp in the glia putativa 10x). Without binding between animals and cells, the independent sample size for inference is not identifiable. The direction from pseudotime would also be sensitive to the choice of the root, fixed by the authors in a cell distant from the exposed group. The data solves only co-expression and composition. [Full Contrasts](../../results/phase5/glia/prox1_interactions.csv)

### What connects a reactive cell to visual function?

| Step | Direct evidence and limit |
|---|---|
| Quiescence and reactivity | Hoang found different nets between zebrafish, bird and mouse and investigated NFI in mouse. In zebrafish, Sahu implicated Notch in the threshold of response to the injury. Detection of Nfia/Nfib/Nfix or Notch1/Hes1/Hes5 does not measure activity. [Hoang](https://pubmed.ncbi.nlm.nih.gov/33004674/) · [Sahu](https://pubmed.ncbi.nlm.nih.gov/34415582/) |
| Cell cycle entry and fate | In zebrafish, Yap participates in the response and generation of photoreceptors. In adult mammals, Laserna observed predominant generation of glia after transient activation of YAP and only a fraction of bipolar-like cells. Xie separated proliferative and neurogenic phases. The Hippo panel includes Wwtr1, which encodes TAZ. The abundance of transcripts does not solve nuclear location or track activity. [Lourenço](https://pubmed.ncbi.nlm.nih.gov/34616723/) · [Laserna](https://pubmed.ncbi.nlm.nih.gov/42318179/) · [Xie](https://pubmed.ncbi.nlm.nih.gov/42604557/) |
| Identity and maturation | Wohlschlegel observed neurogenesis associated with ASCL1 in the glia of fetal human retina and organoids in vitro. In animals, the synaptic entry into glial-derived neurons described by Jorstad supports partial integration. The adult human tissue in Lee is from a donor with RP It's a control. There's no functional regeneration assay on people. [Wohlschlegel](https://pubmed.ncbi.nlm.nih.gov/38039971/) · [Jorstad](https://pubmed.ncbi.nlm.nih.gov/28746305/) |
| Persistence and support | Lee's 17–23 supplements show late stage limits, loss of antibody expression and evidence of cone preservation. Acuity recovery may involve existing photoreceptors. GLUL/RLBP1 in RNA are insufficient to check maintenance of glutamate uptake, metabolic support and barrier function. [Lee Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937340.1/41467_2025_58290_MOESM1_ESM.pdf) |

**Duration and uncertainty of the experimental unit.** We recalculated the mean thresholds of optomotor acuity in the spreadsheet scale. In rd10 (Fig. 7i), the mean difference anti-minor control was +0.0068 in P25, +0.1223 in P35, +0.0398 in P45 and +0.0017 in P60. The legend reports n=8 and five litters, but the numerical fields of the spreadsheet range from 4 to 26 per arm and age. In Rp1 (Fig. 8g/h), the authors cite three litters. In the series started at six months, the contrast at 7 months was +0.0743 and at 13 months −0.0138, the latter with six lines control and two anti. At 13.5 and 14 months, the anti-arm is missing in this series. The series started at two months still shows a positive difference at 14 months (+0.0598) with the two low averages. The discrepancy of lines and sample makes it impossible to infer the exact duration and uncertainty per animal. We do not group time and we do not treat repeated measures as animals. The averages are consistent with the values stored in the formulas. [All lines aggregated by age](../../results/phase5/glia/prox1_acuity.csv)

The permissive state hypothesis predicts different functional destinations even among populations that reenter the cycle. The decisive test requires traceable lineages, a recoverable animal unit, measured basal state independently and separation of survival, maturation, synaptic output, remaining support and visual task. Current results leave open explanations for neuroprotection, recovered composition, technique and stage.

## Reproduction

Python 3.12, [dependencies of Phase 4](../../scripts/phase4/requirements.txt). At the root, in POSIX shell, define `GLIA_CACHE` as external directory for Lee/Li data and `RNA_CACHE` for the four PRPF31 pools. The patterns are `../scratch/phase5/glia` and `../scratch/rna`. The XDR reader is limited to the specific RDS against the manifest. The computational pilot measures consistency of counts and metadata, without estimating biological effect. Metadata and bibliographic readings were cured separately. New numerical downloads amounted to about 1.70 GB, without FASTQ or paid service. Rerun from empty cache also consults GEO for PRPF31 (~131 MB). The reader processes one range of genes and cells at a time and keeps the cell files out of Git. Origin matrixes are not in the repository.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/phase5/glia_fetch.py lee
python scripts/phase5/glia_fetch.py rpgr
python scripts/phase5/glia_organoids.py --pilot
python scripts/phase5/glia_organoids.py
python scripts/phase5/glia_prox1.py
python scripts/phase5/glia_figures.py
python -m unittest discover -s tests/phase5 -p 'test_glia*.py' -v
```

Without independent replicas recoverable, there are no confidence intervals per donor or animal or differential expression tests per cell. Filters, two notes and separate controls delimit descriptive sensitivity. The search for complementary studies was conducted. We directly consulted Lee's article and the numerical data. For the complementary studies of NFI, Notch, YAP and ASCL1, extraction at this stage used the primary summaries in PubMed. The diagnosis of label overlap was added after contrasts to investigate its interpretation.
