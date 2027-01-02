# C6-STRATEGY/1: the eligibility screen of Cycle 5, audited, and what the open data allow

State: VERIFIED. Date: 2027-01-01. Plan: `manifests/cycle6/plans/C6-STRATEGY-1.json`, written before the audit and the searches.
Grade: metadata and planning. No cohort was opened, no reserved accession was queried, and the frozen screen was not changed.
Results: `manifests/cycle6/results/C6-SCREEN-AUDIT-1.json` and `manifests/cycle6/results/C6-STRATEGY-1.json`.

## The screen

`manifests/cycle5/COHORT_ELIGIBILITY.csv` has 141 rows. Eligible: 0. Rows with outcomes opened: 0.
The counts of its summary follow from the table: yes.

| Class | Rows |
|---|---|
| BLOCKED_BY_DATA | 8 |
| DEVELOPMENT_ONLY | 10 |
| INELIGIBLE | 123 |

## Why 7 of 16 known cohorts passed

The scan of the read archive was checked against 16 cohorts this repository already knew.

| Step | Known cohorts |
|---|---|
| kept by the tissue filter | 15 |
| carry a degeneration label in the fields read | 8 |
| passed both | 7 |
| declared or hinted single cell | 11 |

Recall is 7/16 (Wilson 95% interval 0.231 to 0.668). The 9 lost:

| Project | Lost at | Reading | Keys present and not read |
|---|---|---|---|
| PRJNA1106854 | degeneration label | a key that may hold the genotype was present and not read | genetic_modification |
| PRJNA1235223 | degeneration label | a key that may hold the genotype was present and not read | genetic_modification |
| PRJNA1260435 | tissue filter | a genotype or strain key was read and no model label was recognised in it | none |
| PRJNA563908 | degeneration label | a key that may hold the genotype was present and not read | background_strain_sam_s_dpl78, genotype_variation |
| PRJNA707351 | degeneration label | a genotype or strain key was read and no model label was recognised in it | none |
| PRJNA767003 | degeneration label | a genotype or strain key was read and no model label was recognised in it | none |
| PRJNA826720 | degeneration label | a key that may hold the genotype was present and not read | isolate |
| PRJNA840925 | degeneration label | a genotype or strain key was read and no model label was recognised in it | none |
| PRJNA874429 | degeneration label | a genotype or strain key was read and no model label was recognised in it | none |

- The counts of the summary follow from the table.
- The scan kept 15 of 16 known cohorts at the tissue filter and labelled 8; 7 passed both. Of the 9 lost, 8 were lost at the label step and 1 at the tissue filter.
- 216 single-cell retina projects carry no model label in the fields read. The screen says nothing about them: a cohort whose genotype is written in a key that was not read, or in words the label list does not hold, was not seen.
- Zero eligible rows is therefore an observation about this screen. It does not show that no eligible data exist.
- This audit reads the frozen scan. It did not rerun the scan with more keys: that would be a new screen, with its own plan.

Synonyms and aliases: the label list recognised no model in 5 known cohorts
whose genotype or strain key was read, and 4 carried a key that was not read.
The scan was not repeated with more keys or more names: that is item M10 of `PRIORITIES.md` and needs its own plan.

## The eight rows blocked by data

| Row | Origin | G6 | M1 | Reserve |
|---|---|---|---|---|
| GSE261060 | cycle3_candidate;m1_excluded | EXCLUDED_BY_G6_RULE: REGISTERED:GSE261060 | EXCLUDED_BY_M1_RULE: REGISTERED:GSE261060 | none |
| GSE281959 | cycle3_candidate;m1_excluded | EXCLUDED_BY_G6_RULE: REGISTERED:GSE281959 | EXCLUDED_BY_M1_RULE: REGISTERED:GSE281959 | none |
| PRJNA826720 | cycle3_candidate | EXCLUDED_BY_G6_RULE: REGISTERED:PRJNA826720 | EXCLUDED_BY_M1_RULE: REGISTERED:PRJNA826720 | none |
| PRJNA1565336 | sra_scan | BLOCKED_BY_DATA: ASSAY_NOT_DECLARED_SINGLE_CELL;AGE_NOT_IN_PUBLIC_FIELDS;CONTROL_ARM_NOT_L | NOT_SCREENED: COMPATIBILITY_UNKNOWN:ASSAY_NOT_DECLARED_SINGLE_CELL,CONTROL_ARM_NOT_LABELLE | RESERVED_PENDING_OWNER_DECISION |
| E-MTAB-16122 | lead | NOT_SCREENED: DESIGN_NOT_READ | NOT_SCREENED: COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ | LEAVE_UNOPENED_UNTIL_SCREENED |
| E-MTAB-12183 | lead | NOT_SCREENED: DESIGN_NOT_READ | NOT_SCREENED: COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ | LEAVE_UNOPENED_UNTIL_SCREENED |
| PMID:41324324 | lead | NOT_SCREENED: DESIGN_NOT_READ | NOT_SCREENED: COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ | LEAVE_UNOPENED_UNTIL_SCREENED |
| PMID:37440060 | lead | NOT_SCREENED: DESIGN_NOT_READ | NOT_SCREENED: COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ | LEAVE_UNOPENED_UNTIL_SCREENED |

None was opened. A blocked row is not a negative result.

## Four questions of the mandate

**Are there sorted-cone comparisons on a compatible genetic background?**

Searched: cone[All Fields] AND (sorted[All Fields] OR FACS[All Fields] OR "flow cytometry"[All Fields]) AND (rd1[All Fields] OR rd10[All Fields] OR "retinitis pigmentosa"[All Fields]) AND "Mus musculus"[Organism] AND gse[Entry Type]. Found: GSE141601 (6 samples); GSE161622 (17 samples, already used here); GSE168503 (18 samples, already used here); GSE256407 (6 samples); GSE347438 (30 samples); GSE59201 (20 samples). 

UNKNOWN. Of the series returned, the ones already used here compare groups of different strains. The others were read by title only, and a title does not state the strain of the control. No record was opened, so none can be called compatible.

**Is there rd10 P21 cone data with identity independent of the outcomes and libraries before aggregation?**

Searched: the frozen screen of Cycle 5 and the pinned record of the open rd10 P21 single-cell series. 

NOT_FOUND in what was screened: 0 of 141 rows are eligible. In the open series 3 items are not deposited (raw feature-barcode matrix of each library, before aggregation; filtered matrix of each library, before aggregation; mapping of barcode suffix to library), and its cone calls use genes of the cascade. The screen recalled 7/16 known cohorts, so absence in the screen is not absence in the archives.

**Are counts, RNA, metabolism and function linked in the same unit anywhere?**

Searched: (cone[All Fields] OR cones[All Fields]) AND (electroretinogra*[All Fields] OR "light response"[All Fields]) AND ("single cell"[All Fields] OR "RNA-seq"[All Fields]) AND (rd10[All Fields] OR rd1[All Fields] OR P23H[All Fields]) AND "Mus musculus"[Organism] AND gse[Entry Type]. Found: GSE327434 (10 samples). 

NOT_FOUND. The extraction of Cycle 5 (C5-MEASURES/3, seven papers) records: 'Still missing: for one model and one stage, cone RNA, segment structure, soma counts and cone function taken from the same animals.' The series returned by the search were read by title only.

**Are there studies that follow the native function and the fate of cones identified beforehand?**

Searched: C6-NOVELTY/1, the recorded queries of claim N05 (PubMed and Europe PMC). Found: PMID 36977418 (FULL_TEXT_TERMS). 

Label of the recorded search for the survival and function claim: PRIOR_WORK_FOUND. Function of remaining cones in advanced degeneration is reported by the sources listed. Whether a study follows the same identified cones over time was not established by those queries: UNKNOWN.

## Two searches of GEO (metadata only)

| Query | Hits | Reserved, not opened | Series returned (title, samples) |
|---|---|---|---|
| cone[All Fields] AND (sorted[All Fields] OR FACS[All Fields] OR "flow cytometry"[All Fields]) AND (rd1[All Fields] OR rd10[All Fields] OR "retinitis pigmentosa"[All Fields]) AND "Mus musculus"[Organism] AND gse[Entry Type] | 6 | none | GSE141601: HDAC inhibition ameliorates cone survival in retinitis pigmentosa mice (6); GSE161622: Retinitis pigmentosa (RP) mouse cone transcriptom change with Txnip tr (17); GSE168503: Wildtype (wt) mouse cone transcriptome change with Txnip treatment (18); GSE256407: The effect of acute knockout of Nr2e3 on mouse photoreceptor cells (6); GSE347438: A synthetic PGC1a co-activator reprograms microglial immunometabolism  (30); GSE59201: Gene expression changes during retinal development and rod specificati (20) |
| (cone[All Fields] OR cones[All Fields]) AND (electroretinogra*[All Fields] OR "light response"[All Fields]) AND ("single cell"[All Fields] OR "RNA-seq"[All Fields]) AND (rd10[All Fields] OR rd1[All Fields] OR P23H[All Fields]) AND "Mus musculus"[Organism] AND gse[Entry Type] | 1 | none | GSE327434: Halofantrine protects photoreceptors in multiple models of retinal deg (10) |

Source: NCBI GEO DataSets through E-utilities, 2027-01-01, at most 40 records per query, no other filter. Titles are text written by the
submitters; they were read as data. No data file of these series was opened.

## Contract of G4: availability only

Source: GSE183206_series_matrix.txt.gz (sha256 `7f3b150b9bf90a0d…`), pinned series matrix already in custody; nothing was downloaded. Libraries: 4 (rd10_m, rd10_f, wt_m, wt_f).

| Item | State | Basis |
|---|---|---|
| raw feature-barcode matrix of each library, before aggregation | NOT_DEPOSITED | every library lists NONE as supplementary file |
| filtered matrix of each library, before aggregation | NOT_DEPOSITED | the same |
| mapping of barcode suffix to library | NOT_DEPOSITED | no aggregation table among the files; the order of the libraries is inferred |
| reference | STATED | processing lines name the genome build |
| version of the pipeline | STATED | cellranger 3.0.1 |
| aggregation record | PARTLY | the processing lines say the four samples were combined with depth normalised between them |
| empty droplets and controls | NOT_RECOVERABLE_FROM_THE_DEPOSIT | the aggregate holds filtered barcodes only |
| raw reads | IN_THE_READ_ARCHIVE | rebuilding matrices from reads would be an approximate reprocessing, not the original files; it was not started |

Smallest missing set: raw and filtered feature-barcode matrix of each library; the aggregation table and its normalisation mode. The contract of G4 is unchanged and G4 stays BLOCKED.

## Contracts of D02 and G6

| D02 requires | State |
|---|---|
| independent regional counts of rods and cones | ABSENT in every open dataset of this repository |
| tissue RNA and cell-resolved RNA from the same animals | ABSENT |
| anatomical link between the measures | ABSENT |
| identity reference that does not use outcome genes | ABSENT |
| recovery of each cell class | ABSENT |
| control of bias | ABSENT; it can be measured by an independent channel (Z of the rank table) or bounded by a stated radius, which widens the interval |
| justified margin, variance, precision, number of animals and controls | NOT_SET; the minimum of G6 is not borrowed |

| G6 requires | State |
|---|---|
| first eligible reserve, chronology and attestations of the custodian | PRESERVED; the reserve was not opened and no cohort was substituted |
| rd10 P21 untreated against wild type, whole retina, single-cell RNA | NOT_CHECKED: checking needs the reserve |
| at least six animals per arm, one litter per animal, pairs of the same sex and batch, balance of sexes | NOT_CHECKED |
| independent identity, control of selection, coverage, bias, outcomes not yet examined | NOT_CHECKED |
| every other requirement of the frozen contract | the frozen contract is the authority and was not edited |
| no replication declared from P23H, rd1 or F1 | HELD: none is declared |

## O08: what the public references cover

The human atlas (PMID 41578023, open-access text PMC13050529): the article text gives these numbers beside "donors": 122 donors, 125 donors, 57 donors, 65 donors, 75 donors, 91 donors;
beside "cells" or "nuclei": 3.4 million cells, 3.9 million cells, 3.9 million single nuclei. They describe the published source.
Cycle 6 examined 0 cells, 0 donors, 0 cell types and
0 studies of it. Expression tables: NOT_READ: the hosts that serve the atlas are outside the network policy of this session, and no bulk download was attempted. Marker specificity: NOT_COMPUTED.
A reference atlas of healthy tissue is not a replication of a disease finding, and it does not replace controls of the same model.

| Source | Modality | Unit | Units examined | Function in the same unit |
|---|---|---|---|---|
| Human retina atlas (PMID 41578023) | single-nucleus and single-cell RNA and c | donor | 0 | none |
| Sorted cones, rd1 (FVB) P21 minus BALB/c P21 | sorted-cone RNA | retina (1,000 sorted cones each) | 12 | none: no light response was measured in the same u |
| Sorted cones, Rho-/- P90 minus C57BL/6J P35 | sorted-cone RNA | retina (1,000 sorted cones each) | 7 | none: no light response was measured in the same u |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 2 months | bulk retina RNA | replicate; animals per replicate not stated in the | 6 | none: no light response was measured in the same u |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 4 months | bulk retina RNA | replicate; animals per replicate not stated in the | 6 | none: no light response was measured in the same u |
| Bulk retina, GSE3249, Rpe65-/- vs wild type at 6 months | bulk retina RNA | replicate; animals per replicate not stated in the | 6 | none: no light response was measured in the same u |
| Bulk retina, GSE94534, rd10 vs wild type at P30 | bulk retina RNA | sample of two retinas | 6 | none: no light response was measured in the same u |
| Bulk retina, GSE156533, Rho P23H/WT vs wild-type littermates | bulk retina RNA | whole retina of one mouse, as the record lists sex | 7 | none: no light response was measured in the same u |
| Bulk retina, GSE200621, rd10 with saline vs wild type at P28 | bulk retina RNA | sample; the record does not say what a sample hold | 6 | none: no light response was measured in the same u |
| Bulk retina, GSE238216, Rpe65-/- vs wild type at P64, base d | bulk retina RNA | one retina of one mouse | 8 | none: no light response was measured in the same u |
| Single-cell rd10 against wild type (D03), shared cone calls, | single-cell RNA | mouse (4, one library each) | 4 | none: no light response was measured in the same u |

Full table: `manifests/cycle6/products/O08/public_reference_coverage.csv` (11 rows).

### Correlations across retinas (F2 exploratory, post hoc)

| Group | Retinas | Pairs | Smallest p | Smallest Holm p | An edge is possible |
|---|---|---|---|---|---|
| BALBc_P21 | 6 | 28 | 1/360 | 7/90 | no |
| C57BL6J_P35 | 3 | 28 | 1/3 | 1 | no |
| RhoKO_P90 | 4 | 28 | 1/12 | 1 | no |
| rd1_P21 | 6 | 28 | 1/360 | 7/90 | no |

Network: UNAVAILABLE: no group has enough retinas for any pair to reach the threshold after correction. 84 correlations are stored in `manifests/cycle6/products/O08/coexpression_edges.csv`; 0 are edges.
With six retinas the smallest p is 2/720 and the smallest Holm p is 28 x 2/720 = 7/90, above 1/20. If no group has more retinas, no edge can exist and the network is reported as unavailable. A correlation across retinas is not coexpression within a cell, an inverse one is not compensation, and a set of correlations is not a causal network.

### Datasets used more than once

| Dataset | Uses | Earlier | In Cycle 6 | Independent evidence |
|---|---|---|---|---|
| GSE183206 | 7 | D03; C5-WITHIN/1; C5-ARTIFACT/1 (reference) | C6-AUDIT/1; C6-REPLAY/1; C6-SIGNALS/1; C6-STRATEGY/1 (availability check, metadata only) | no: every use reads the same animals; agreement between uses is not replication |
| GSE156533 | 5 | C5-ARTIFACT/1 | C6-AUDIT/1; C6-REFIT/1; C6-PANEL/1; C6-SIGNALS/1 | no: every use reads the same animals; agreement between uses is not replication |
| GSE161622 | 5 | C5-SORTED/1 | C6-AUDIT/1; C6-INFLUENCE/1; C6-SIGNALS/1; C6-STRATEGY/1 (correlations) | no: every use reads the same animals; agreement between uses is not replication |
| GSE168503 | 5 | C5-SORTED/1 | C6-AUDIT/1; C6-INFLUENCE/1; C6-SIGNALS/1; C6-STRATEGY/1 (correlations) | no: every use reads the same animals; agreement between uses is not replication |
| GSE200621 | 5 | C5-ARTIFACT/1 | C6-AUDIT/1; C6-REFIT/1; C6-PANEL/1; C6-SIGNALS/1 | no: every use reads the same animals; agreement between uses is not replication |
| GSE238216 | 5 | C5-ARTIFACT/1 | C6-AUDIT/1; C6-REFIT/1; C6-PANEL/1; C6-SIGNALS/1 | no: every use reads the same animals; agreement between uses is not replication |
| GSE3249 | 5 | C5-ARTIFACT/1 | C6-AUDIT/1; C6-REFIT/1; C6-PANEL/1; C6-SIGNALS/1 | no: every use reads the same animals; agreement between uses is not replication |
| GSE94534 | 5 | C5-ARTIFACT/1 | C6-AUDIT/1; C6-REFIT/1; C6-PANEL/1; C6-SIGNALS/1 | no: every use reads the same animals; agreement between uses is not replication |

## Limits

- The audit reads a frozen screen; it did not run a new one.
- GEO was searched with two queries. ENA, BioStudies, institutional repositories and Dryad were not searched in this block.
- The correlation table cannot show coexpression within a cell: each value is one library of pooled sorted cones.
