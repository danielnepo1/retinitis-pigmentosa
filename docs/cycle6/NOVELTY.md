# C6-NOVELTY/1: recorded search for prior work (O10)

Searched on 2027-01-01. Queries: 21, answered: 21. Plan: `manifests/cycle6/plans/C6-NOVELTY-1.json`, written before
the first query; three narrower queries were added after the first hit lists were read (`C6-NOVELTY-1a.json`) and are marked.
Matrix, one row per query: `manifests/cycle6/products/O10/novelty_matrix.csv`. Exact queries and the first eight records of
each: `search_log.json`. Confirmed records (76): `records.json`. Reading notes: `nearest_studies.json`.

A search that finds nothing leaves novelty unknown. No result is called novel, first or unprecedented. The label of the C5-SORTED/1 addendum stays unknown.

## Sources and limits

- PubMed through NCBI E-utilities (title and abstract fields as written in each query) and Europe PMC (full text of
  open-access articles, abstracts of the rest). Sorted by relevance; the first eight records of each query were kept.
- For the nearest studies with an open-access copy, the full text was searched for the terms of the claim and the sentences
  around them were read. Other studies were read by abstract or by title, as stated for each.
- Not searched: Embase, Scopus, Web of Science, preprint servers directly, patents, conference abstracts, and any language
  other than what the two services index. A query is a few phrases; a different phrasing could find other work.
- The twelve PMIDs named by the owner were each confirmed against PubMed: yes.
- Records flagged as retracted, corrected or of concern among those confirmed: none flagged in the PubMed record types.
- No dataset was opened by this search and no reserved accession was used as a query.

## The twelve starting records, as confirmed

| PMID | First author | Year | Journal | DOI | Title | Retraction or correction flag in the record |
|---|---|---|---|---|---|---|
| 35413909 | Karademir D | 2022 | BMC Biol | 10.1186/s12915-022-01280-9 | Single-cell RNA sequencing of the retina in a model of retinitis pigmentosa reveals early responses to degeneration in rods and cones. | none |
| 33847261 | Xue Y | 2021 | Elife | 10.7554/eLife.66240 | AAV-Txnip prolongs cone survival and vision in mouse models of retinitis pigmentosa. | none |
| 27551484 | Murakami Y | 2015 | Cell Death Discov | 10.1038/cddiscovery.2015.58 | Necrotic enlargement of cone photoreceptor cells and the release of high-mobility group box-1 in retinitis pigmentosa. | none |
| 36977418 | Ellis EM | 2023 | Curr Biol | 10.1016/j.cub.2023.03.007 | Cones and cone pathways remain functional in advanced retinal degeneration. | none |
| 25957687 | Aït-Ali N | 2015 | Cell | 10.1016/j.cell.2015.03.023 | Rod-derived cone viability factor promotes cone survival by stimulating aerobic glycolysis. | none |
| 39932789 | Caruso SM | 2025 | J Clin Invest | 10.1172/JCI185796 | Ablating VHL in rod photoreceptors modulates RPE glycolysis and improves preclinical model of retinitis pigmentosa. | none |
| 41769936 | Clérin E | 2026 | Invest Ophthalmol Vis Sci | 10.1167/iovs.67.3.2 | Combined Expression of hRdCVF and hRdCVFL Through AAV-Mediated Delivery for the Treatment of Retinitis Pigmentosa. | none |
| 41578023 | Li J | 2026 | Nat Genet | 10.1038/s41588-025-02454-1 | Single-cell atlas of the transcriptome and chromatin accessibility in the human retina. | none |
| 40157442 | Duncan JL | 2025 | Am J Ophthalmol | 10.1016/j.ajo.2025.03.039 | Characterization of Visual Field Loss Over 4 Years in the Rate of Progression in USH2A-Related Retinal Degeneration (RUSH2A) Study. | none |
| 42986169 | Miller AK | 2026 | Transl Vis Sci Technol | 10.1167/tvst.15.11.7 | Static Perimetry-OCT Topographical Overlay Findings in the RUSH2A Study. | none |
| 42842903 | Sahel JA | 2026 | N Engl J Med | 10.1056/NEJMoa2602215 | Optogenetic Therapy for Restoring Aspects of Visual Function. | none |
| 28712537 | Russell S | 2017 | Lancet | 10.1016/S0140-6736(17)31868-8 | Efficacy and safety of voretigene neparvovec (AAV2-hRPE65v2) in patients with RPE65-mediated inherited retinal dystrophy: a randomised, controlled, open-label, phase 3 trial. | none |

Each identifier matched one record. Corrections that PubMed links from a record without a publication type were not looked for.
The two RUSH2A records and the three trial records are clinical publications: they are cited as context only and no
individual record of theirs was opened.

## Result by candidate contribution

| Row | Proposal | Candidate contribution | Queries | Hits (each query) | Label |
|---|---|---|---|---|---|
| N01 | A | In cones of an RP model, Gnat2 RNA is lower relative to Cnga3 and Pde6c, across several rules for selecting the cone cells. | 3 | 5, 0, 7 | CLOSE_PRIOR_WORK |
| N02 | B | In whole-retina RNA of degeneration models, the conclusion about cone genes depends on the reference genes; the change between two readings can be split into a reference step and a panel step. | 3 | 5, 0, 4 | CLOSE_PRIOR_WORK |
| N03 | A and B | In physically sorted cones of rd1 against wild type, the sign of a cone phototransduction score depends on Opn1sw and on the choice of genes, and genotype is confounded with strain. | 3 | 1, 0, 1 | UNKNOWN |
| N04 | A (O02) | Pde6c RNA is higher in sorted rd1 cones than in BALB/c cones, and this is not evidence of compensation because two wild-type strains differ as much. | 2 | 6, 1 | CLOSE_PRIOR_WORK |
| N05 | C | Cone survival and native cone light responses dissociate in retinal degeneration. | 4 | 7, 33, 1, 7 | PRIOR_WORK_FOUND |
| N06 | D | An evidence atlas of cone states and recovery in RP models, with the quality of temporal links and of recovery windows. | 2 | 1, 18 | UNKNOWN |
| N07 | E | Several mechanisms of secondary cone degeneration give the same observations; a statement of which measurements would tell them apart. | 2 | 5, 1 | CLOSE_PRIOR_WORK |
| N08 | method | A permutation p is computed with every label-dependent step (reference, gene selection, normalisation) repeated for each assignment. | 2 | 1, 1 | METHOD_KNOWN |

Labels: `PRIOR_WORK_FOUND` (a publication makes the same comparison on the same kind of data), `CLOSE_PRIOR_WORK` (the same
question with other data or another method, or the same data for another question), `METHOD_KNOWN`, `UNKNOWN` (the recorded
searches found no such publication; originality stays uncertain). No row carries a label of originality, by design.

### N01: CLOSE_PRIOR_WORK

In cones of an RP model, Gnat2 RNA is lower relative to Cnga3 and Pde6c, across several rules for selecting the cone cells.

The authors of the rd10 single-cell data report that several phototransduction genes, Gnat2, Opn1sw, Opn1mw and Guca1b among them, are downregulated in rd10 cones before the cones degenerate. The fall of Gnat2 in rd10 cones is therefore published, on the same data. The open-access text does not mention Cnga3 or Pde6c. The recorded searches found no publication of Gnat2 taken relative to Cnga3 and Pde6c, nor of its stability across rules for calling cones.

| Study | Read | Note |
|---|---|---|
| Karademir D 2022, BMC Biol, PMID 35413909, doi:10.1186/s12915-022-01280-9 | FULL_TEXT_TERMS | Source of GSE183206. One sentence names Gnat2 among phototransduction genes downregulated in rd10 cones; Cnga3 and Pde6c do not occur in the text. |
| Chen Y 2022, Int J Mol Sci, PMID 36293024, doi:10.3390/ijms232012170 | FULL_TEXT_TERMS | Single-cell rd1 retina. A figure legend lists changes of the PDE6 and CNG channel genes, Pde6c and Cnga3 among them, in rods and in cones. The direction was not read from the figure. |
| Xu W 2022, Int Ophthalmol, PMID 35147831, doi:10.1007/s10792-022-02238-0 | TITLE | RNA-seq and ATAC-seq of a phosphodiesterase 6 mutation model. |
| Nguyen L 2025, Genes (Basel), PMID 41010033, doi:10.3390/genes16091088 | TITLE | Review of single-cell transcriptomics in inherited retinal dystrophies. |

### N02: CLOSE_PRIOR_WORK

In whole-retina RNA of degeneration models, the conclusion about cone genes depends on the reference genes; the change between two readings can be split into a reference step and a panel step.

Deconvolution of bulk retina by cell type with single-cell references is published, with a benchmark of healthy retinas and a cohort with age-related macular degeneration. That answers composition by another method and in another disease. The recorded searches found no publication that splits the change between two marker-based readings of degenerating mouse retina into a reference step and a panel step, nor one that tests Arr3 and Rxrg as a reference.

| Study | Read | Note |
|---|---|---|
| Guo S 2023, bioRxiv, PMID 37873318, doi:10.1101/2023.10.10.561733 | ABSTRACT | A deconvolution framework for bulk tissue using matched single-cell data; retina benchmark; 453 patients with age-related macular degeneration. |
| Wang JH 2023, Invest Ophthalmol Vis Sci, PMID 37099020, doi:10.1167/iovs.64.4.32 | TITLE | Retinal ageing transcriptome and cellular landscape. |

### N03: UNKNOWN

In physically sorted cones of rd1 against wild type, the sign of a cone phototransduction score depends on Opn1sw and on the choice of genes, and genotype is confounded with strain.

The source publication of the sorted-cone libraries studies the effect of a gene therapy on cone survival. Its open-access text compares treated with control cones within a strain, names three strains, and does not mention Gnat2 or Pde6c; Opn1sw occurs only as an antibody. The recorded searches found no publication that compares the control cones of rd1 with wild-type cones for cone phototransduction transcripts, nor one on the dependence of such a score on Opn1sw. Originality stays uncertain.

| Study | Read | Note |
|---|---|---|
| Xue Y 2021, Elife, PMID 33847261, doi:10.7554/eLife.66240 | FULL_TEXT_TERMS | Source of the sorted-cone libraries. Terms searched: Opn1sw, BALB, FVB, Pde6c, Gnat2, strain. |
| He J 2022, Theranostics, PMID 35401812, doi:10.7150/thno.67954 | TITLE | The only record of the first PubMed query; about microglia. |

### N04: CLOSE_PRIOR_WORK

Pde6c RNA is higher in sorted rd1 cones than in BALB/c cones, and this is not evidence of compensation because two wild-type strains differ as much.

A published study of three mouse models reports an increase of cone-specific genes in Rd1 at the peak of rod death and discusses compensatory mechanisms. A rise of cone genes in rd1 retina is therefore published, with a compensatory framing. Cycle 6 differs in material (sorted cones, one age) and in reading: two wild-type strains differ by a similar amount, so the rise is not taken as compensation. Whether that study names Pde6c was not read: only its abstract is open.

| Study | Read | Note |
|---|---|---|
| Brunet AA 2023, Adv Exp Med Biol, PMID 37440055, doi:10.1007/978-3-031-27681-1_50 | ABSTRACT | Cnga3-/-, Pde6c cpfl1 and Rd1 mice followed over time for visual function and gene expression. |
| Deng WT 2013, J Neurosci, PMID 23864662, doi:10.1523/JNEUROSCI.1536-13.2013 | TITLE | Cone phosphodiesterase delivered to rods of a rod phosphodiesterase model: an experimental substitution, not an endogenous rise. |
| Majumder A 2015, J Neurosci, PMID 26085644, doi:10.1523/JNEUROSCI.3563-14.2015 | TITLE | Exchange of cone for rod phosphodiesterase catalytic subunits in rods. |
| Chen Y 2022, Int J Mol Sci, PMID 36293024, doi:10.3390/ijms232012170 | FULL_TEXT_TERMS | Single-cell rd1: a figure legend lists Pde6c among genes shown for cones; direction not read. |

### N05: PRIOR_WORK_FOUND

Cone survival and native cone light responses dissociate in retinal degeneration.

That cones can survive without a normal light response, and that surviving cones can still respond to light, is published: single-cell recordings of light responses from degenerating cones after most rods have died, and earlier work on the reactivation of dormant cones. The subject of proposal C is established. What a new text could add is a synthesis that keeps the unit and the kind of response apart, not a finding.

| Study | Read | Note |
|---|---|---|
| Ellis EM 2023, Curr Biol, PMID 36977418, doi:10.1016/j.cub.2023.03.007 | FULL_TEXT_TERMS | Degenerating cones keep functional cyclic-nucleotide-gated channels and give light responses; the text uses the word dormant for cones that lost outer segments and pedicles. |
| Simon CJ 2025, iScience, PMID 40171489, doi:10.1016/j.isci.2025.112106 | ABSTRACT | Opsin and arrestin expression continues in the cone cell body during outer segment degeneration in two models; a channel-based reactivation improved visual function in mice. |
| Busskamp V 2010, Science, PMID 20576849, doi:10.1126/science.1190897 | TITLE | Genetic reactivation of cone photoreceptors restores visual responses in retinitis pigmentosa. |
| Wang W 2016, Cell Rep, PMID 27050517, doi:10.1016/j.celrep.2016.03.022 | TITLE | Two-step reactivation of dormant cones in retinitis pigmentosa. |

### N06: UNKNOWN

An evidence atlas of cone states and recovery in RP models, with the quality of temporal links and of recovery windows.

The recorded searches returned narrative reviews of cone rescue and of therapies. None was identified, by title, as a structured map of cone states with the quality of temporal links and of recovery windows. No record was read beyond its title, so this says little: originality stays uncertain.

| Study | Read | Note |
|---|---|---|
| Kaplan HJ 2021, Taiwan J Ophthalmol, PMID 35070660, doi:10.4103/tjo.tjo_46_21 | TITLE | Review: metabolic rescue of cone photoreceptors in retinitis pigmentosa. |
| Nguyen XT 2023, Int J Mol Sci, PMID 37108642, doi:10.3390/ijms24087481 | TITLE | Review: clinical management and emerging therapies. |

### N07: CLOSE_PRIOR_WORK

Several mechanisms of secondary cone degeneration give the same observations; a statement of which measurements would tell them apart.

Mathematical models of secondary cone loss are published, among them an inverse problem that derives testable conditions under which the trophic factor mechanism reproduces the spatial and temporal patterns of human disease, and models of the metabolic contribution. They analyse one mechanism at a time. The recorded searches found no publication that sets several mechanisms side by side and states which observations of counts, RNA and function cannot tell them apart.

| Study | Read | Note |
|---|---|---|
| Roberts PA 2022, Front Aging Neurosci, PMID 35585866, doi:10.3389/fnagi.2022.765966 | ABSTRACT | Partial differential equation model; inverse problem for the trophic factor hypothesis. |
| Roberts PA 2022, J Theor Biol, PMID 34687673, doi:10.1016/j.jtbi.2021.110938 | ABSTRACT | Reaction-diffusion models of the trophic factor hypothesis; conditions for cone degeneration after loss of a patch of rods. |
| Camacho ET 2016, J Theor Biol, PMID 27519951, doi:10.1016/j.jtbi.2016.08.001 | TITLE | Model quantifying the metabolic contribution to photoreceptor death. |
| Camacho ET 2013, J Theor Biol, PMID 23063618, doi:10.1016/j.jtbi.2012.09.034 | TITLE | Model of progression through photoreceptor interactions. |

### N08: METHOD_KNOWN

A permutation p is computed with every label-dependent step (reference, gene selection, normalisation) repeated for each assignment.

Repeating every data-dependent step inside a resampling scheme is established statistical practice; the cited paper is a standard reference for the bias that arises when gene selection is left outside. The refit of Cycle 6 applies that practice to its own earlier code. It is a correction, not a candidate for originality.

| Study | Read | Note |
|---|---|---|
| Ambroise C 2002, Proc Natl Acad Sci U S A, PMID 11983868, doi:10.1073/pnas.102102699 | TITLE | Selection bias in gene extraction on the basis of microarray gene-expression data. |

## What this means for the results of this cycle

- The fall of Gnat2 in rd10 cones is in the publication of the data. Cycle 6 cannot present it as its own observation.
- A rise of cone genes in rd1 retina is published and was discussed as compensation. The reading of Cycle 6 goes the other
  way for Pde6c in sorted cones, and rests on a strain comparison that the published study may or may not have had.
- That surviving cones can lose and keep light responses is established. Proposal C can only be a synthesis.
- For the decomposition of the bulk readings, for the dependence of the sorted-cone sign on Opn1sw, and for an atlas of
  temporal links, the recorded searches found no publication. That is a statement about these searches.

## Five working questions

INTERNAL. Five working questions. Nothing here is submitted, deposited or sent to anyone. Every number in a sheet is an entry of its list 'numbers' with the file it comes from. The other fields carry no number. F1 and F2 are never combined in one statement.

### A. Robustness of the relative Gnat2 signal across cone selection rules

Kind: reanalysis. Evidence grade of its results: F2. Decision: MERGE_INTO B, as a worked example.

| Field | Content |
|---|---|
| Question | Does Gnat2 RNA, taken relative to Cnga3 and Pde6c, stay below the comparators in cones of RP models in independent data, and how does the way the cones are identified change what it means? |
| Nearest studies | Karademir D 2022, BMC Biol, PMID 35413909, doi:10.1186/s12915-022-01280-9; Chen Y 2022, Int J Mol Sci, PMID 36293024, doi:10.3390/ijms232012170 |
| Shared data | The single-cell rd10 series of the Observatory, the sorted-cone libraries and the bulk tables, all already exposed. |
| Analysis already published | The authors of the rd10 single-cell data report the fall of Gnat2, with other phototransduction genes, in rd10 cones before degeneration. |
| Specific difference of Cycle 6 | The contrast inside the cascade, its arithmetic over overlapping selections of cone cells, and its direction in the other open contexts. |
| Favourable finding | The contrast is below zero in every selection of the rd10 data, whatever the weights of the two comparators, and Gnat2 is lower in most open contexts. |
| Negative result | The selections are the same mice counted again; the within-cone reading was infeasible; the first prediction of the Observatory was refuted. |
| Largest threat to the reading | Cones are called with genes of the same cascade, and a relative RNA contrast is not an activity of the protein. |
| Main figure | The contrast by selection with the range over weights, beside its direction by context. |
| Pending dependency | An independent cohort with cone identity measured apart from the outcome. The one reserved for this stays closed. |
| Feasibility | Low as a paper of its own. |
| Numbers, each with its file | S is below zero in 8 of 8 selections of the same 4 mice. (`manifests/cycle6/results/C6-RECORDS-AUDIT-1.json`)<br>S is lower in 6 of the 7 contexts where it can be computed; Gnat2 is lower in 8 of 10. (`manifests/cycle6/results/C6-SIGNALS-1.json`)<br>With 2 mice against 2 the smallest two-sided p is 1/3. (`manifests/cycle6/results/C6-RECORDS-AUDIT-1.json`) |
| Rows of the novelty matrix | N01 |

### B. Cell composition and normalization in retinal transcriptomics

Kind: methodological reanalysis. Evidence grade of its results: F2. Decision: SELECTED for the internal draft.

| Field | Content |
|---|---|
| Question | How far do cell composition, the fall of marker genes and the choice of the denominator change what whole-retina and sorted-cell RNA say about cone genes in degeneration models? |
| Nearest studies | Guo S 2023, bioRxiv, PMID 37873318, doi:10.1101/2023.10.10.561733; Xue Y 2021, Elife, PMID 33847261, doi:10.7554/eLife.66240; Karademir D 2022, BMC Biol, PMID 35413909, doi:10.1186/s12915-022-01280-9 |
| Shared data | Five public bulk series and two public sorted-cone series, each pinned by digest; all already exposed. |
| Analysis already published | Deconvolution of bulk retina by cell type, in health and in age-related macular degeneration. A rise of cone genes in rd1 retina, discussed as compensation. |
| Specific difference of Cycle 6 | One registered marker-based rule read on several public series; the change between two readings split into a reference step and a panel step; the reference genes tested before use; the sorted-cone sign traced to single genes; a wild-type yardstick for strain. |
| Favourable finding | The instability is reproducible and has a stated source: most of the change between the two bulk readings comes from the reference, and the sorted-cone sign turns with the choice of genes while staying stable to the choice of retinas. |
| Negative result | No contrast survives adjustment in the registered sense; the two identity genes disagree in most contexts; the rise of Pde6c cannot be told from strain; with three samples against three nothing reaches the threshold after correction. |
| Largest threat to the reading | Every analysis is exploratory on data already read, by one author who knew the results; the series carry no independent measure of composition; genotype and strain are one column in the sorted data. |
| Main figure | For each bulk contrast the three adjusted readings with the two steps, beside the sorted-cone difference by gene and by panel. |
| Pending dependency | A reviewer who did not write the code. Wild-type cones of the matching strain would turn one limit into a test. |
| Feasibility | High: everything needed is public, pinned and recomputed by separate code. |
| Numbers, each with its file | Main reading 4 ARTIFACT, 0 SURVIVES, 3 INDETERMINATE; identity-only reading 1, 0, 6. (`manifests/cycle5/artifact/result.json`)<br>The reference step is the larger one in 6 of 7 contrasts and both steps are negative in 7 of 7. (`manifests/cycle6/results/C6-PANEL-1.json`)<br>Arr3 and Rxrg are discordant in 7 of 9 contexts. (`manifests/cycle6/results/C6-SIGNALS-1.json`)<br>41 of 63 gene subsets give a sorted-cone difference below zero; the six-gene mean differs by -0.203 between rd1 and BALB/c and by +0.858 between two wild-type groups. (`manifests/cycle6/results/C6-INFLUENCE-1.json`)<br>Separate code reproduces 1425 of 1425 recorded values of the two Cycle 5 readings. (`manifests/cycle6/results/C6-AUDIT-1.summary.json`) |
| Rows of the novelty matrix | N02, N03, N04, N08 |

### C. Cone survival and native light responses in retinal degeneration

Kind: evidence synthesis. Evidence grade of its results: F2. Decision: MERGE_INTO D.

| Field | Content |
|---|---|
| Question | Where do integrity, survival and light response of cones come apart in published work, once the unit and the kind of response are kept as reported? |
| Nearest studies | Ellis EM 2023, Curr Biol, PMID 36977418, doi:10.1016/j.cub.2023.03.007; Simon CJ 2025, iScience, PMID 40171489, doi:10.1016/j.isci.2025.112106; Busskamp V 2010, Science, PMID 20576849, doi:10.1126/science.1190897; Wang W 2016, Cell Rep, PMID 27050517, doi:10.1016/j.celrep.2016.03.022 |
| Shared data | Published reports only; no new data. |
| Analysis already published | Cones that lose outer segments can survive and still respond to light; their reactivation has been reported in animal models. |
| Specific difference of Cycle 6 | A table that refuses to merge units: a response of the animal is not assigned to a cell. |
| Favourable finding | None of its own yet. |
| Negative result | The subject is established, so a new text would be a synthesis and not a finding. |
| Largest threat to the reading | Selective reading of a large literature without a registered search. |
| Main figure | Survival against function, by model and unit, with empty cells shown as empty. |
| Pending dependency | Front 6C of this cycle. |
| Feasibility | Moderate, as a section of D. |
| Numbers, each with its file | none yet |
| Rows of the novelty matrix | N05 |

### D. Evidence atlas of cone states and recovery in retinitis pigmentosa models

Kind: evidence synthesis. Evidence grade of its results: F2. Decision: KEEP, second in line, after front 6C.

| Field | Content |
|---|---|
| Question | What is the quality of the temporal links between cone states in published models, what recovery has been published, and which gaps forbid a defined recovery window? |
| Nearest studies | Kaplan HJ 2021, Taiwan J Ophthalmol, PMID 35070660, doi:10.4103/tjo.tjo_46_21; Nguyen XT 2023, Int J Mol Sci, PMID 37108642, doi:10.3390/ijms24087481 |
| Shared data | The claims extracted in Cycle 5 from published papers. |
| Analysis already published | Narrative reviews of cone rescue and of therapies. |
| Specific difference of Cycle 6 | Each claim keeps its unit, its relation to the other claims and its censoring; a window is reported only when one unit was followed. |
| Favourable finding | None yet: the atlas is front 6C of this cycle. |
| Negative result | Expected: most sequences are rebuilt across studies and give no window. |
| Largest threat to the reading | The set of papers was chosen by earlier cycles and is not a systematic sample. |
| Main figure | A precedence graph whose edges are drawn by the kind of link. |
| Pending dependency | Front 6C; a registered search if it is to be called systematic. |
| Feasibility | Moderate. |
| Numbers, each with its file | 87 claims of 7 papers were extracted in Cycle 5. (`docs/cycle5/README.md`) |
| Rows of the novelty matrix | N06 |

### E. Identifiability of secondary cone degeneration mechanisms

Kind: hypothesis and methods article. Evidence grade of its results: F1. Decision: KEEP, third in line, as methodology only.

| Field | Content |
|---|---|
| Question | Which proposed mechanisms of secondary cone degeneration give the same observations of counts, RNA and function, and which added measurement would tell them apart under stated assumptions? |
| Nearest studies | Roberts PA 2022, Front Aging Neurosci, PMID 35585866, doi:10.3389/fnagi.2022.765966; Roberts PA 2022, J Theor Biol, PMID 34687673, doi:10.1016/j.jtbi.2021.110938; Camacho ET 2016, J Theor Biol, PMID 27519951, doi:10.1016/j.jtbi.2016.08.001; Camacho ET 2013, J Theor Biol, PMID 23063618, doi:10.1016/j.jtbi.2012.09.034 |
| Shared data | None: simulated cohorts only. |
| Analysis already published | Mathematical models of single mechanisms, the trophic factor hypothesis and the metabolic contribution among them, with conditions that could be tested. |
| Specific difference of Cycle 6 | Several mechanisms set side by side, with counterexamples in which different causes give the same data. |
| Favourable finding | None yet: the simulations are front 6D of this cycle. |
| Negative result | A reproducible demonstration that a question cannot be answered from given measurements is the intended result. |
| Largest threat to the reading | A simulator returns what was put into it. The result would test designs and say nothing new about biology. |
| Main figure | Observations by mechanism, with the cells that coincide marked. |
| Pending dependency | Front 6D. |
| Feasibility | Moderate, restricted to synthetic methodology. |
| Numbers, each with its file | none yet |
| Rows of the novelty matrix | N07 |

## Grouping and choice

A is a worked example of B. C is a section of D. E stands apart and is synthetic. Not as papers of their own: A, C. Selected for the internal draft: B.

Its question is one sentence, its inputs are public and pinned, its arithmetic is recomputed by separate code, its main results are negative or cautionary and do not rest on a favourable trend, and the recorded searches found close work by another method but not this comparison. That last point leaves originality uncertain; it does not establish it.
