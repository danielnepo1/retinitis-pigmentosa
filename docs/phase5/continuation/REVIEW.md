# Scientific basis, adversarial review and validation limits

**24 December 2026 UTC** · [Independent code review](ASSESSMENT.md) · [Recorded run](../../../manifests/phase5_ext/execution.txt) · [Negative results](NEGATIVE_RESULTS.md)

## G0 and G1 · Continuity verified

Before starting new studies, the team checked remote branches, pull requests and open issues. The search identified [PR 1](https://github.com/danielnepo1/retinose-pigmentar/pull/1) and [PR 2](https://github.com/danielnepo1/retinose-pigmentar/pull/2) and no other open issues. PR 2 already included a Phase 5 edition. Git confirmed the three references in ancestry order. This extension was developed on `fase5/continuidade-mecanismos` without automatic merging.

| Reference | Confirmed starting SHA |
|---|---|
| `main` | `23294062f00d866585d77c7fdd13ec27471844ac` |
| `fase4/validacao-independente` | `7d17379eb8b0e39ea34db42ad236c0f2815e3b6f` |
| `fase5/validacao-funcional` | `84d64f32c2544dd3ed70c8649af5b987bbb103fe` |

The baseline contained 15 commits after Phase 4. No applicable `AGENTS.md` was present. We reviewed the README, privacy rules, required [Phase 4](../../phase4/) documentation and tables, its five [protocols](../../phase4/PROTOCOLS/), and the hypothesis registry, reviews, drafts and results of the [first Phase 5 edition](../FINAL_REPORT.md). We preserved 78 frozen Phase 4 files, 82 files from the initial Phase 5 edition and the existing RPGR, IDUA, Lee and Wögenstein results. A separate continuation directory kept historical files and inventories reproducible.

The following historical audit commands refer to the original checkout before English path migration.

~~~sh
git ls-remote origin 'refs/heads/*'
git merge-base --is-ancestor 23294062f00d866585d77c7fdd13ec27471844ac 7d17379eb8b0e39ea34db42ad236c0f2815e3b6f
git merge-base --is-ancestor 7d17379eb8b0e39ea34db42ad236c0f2815e3b6f 84d64f32c2544dd3ed70c8649af5b987bbb103fe
git merge-base --is-ancestor 84d64f32c2544dd3ed70c8649af5b987bbb103fe HEAD
git diff --exit-code 7d17379 HEAD -- docs/fase4 scripts/fase4 tests/fase4 manifests/fase4 resultados/fase4
git diff --exit-code 84d64f3 HEAD -- Painel.html scripts/fase5 tests/fase5 resultados/fase5 manifests/fase5 docs/fase5/PROTOCOLOS
~~~

The audit recounted 96 genes, 73 strict, 480 main pairs of 46 genes and no sustained spectral periodicity. The alternative Roushar refit at 86 positions gave a gain of −0.001539602 and agreed with the deposited predictions in all five subsets. McKee's tests, RDH12 deduplication, RPGR contrasts and RUSH2A synthetic contract were preserved and verified in the regression scope. The entire processing of the historical collection has not been re-made.

## G2 to G4 · who did what and in what order

| Level | Responsibility and method | Control point |
|---|---|---|
| N0 · organization | Coordination and scripts of inventory, version and presentation | Preserve the first 53 entries and their states, incorporate 17 new ones and explain the nine blocks. |
| N1 · recovery | Coordination and study leads. GitHub, PubMed, ClinicalTrials.gov, bibliographic search and direct consultation of articles, records, deposits and APIs | Register origin and conditions of use. Distinguish indexed sizes from retrieved files and HTTP error hashes from data hashes. |
| N2 · engineering | Coordination in RHO and clinical. Dedicated agents of energy, RNA and lysosomes | Protein reference, scales, hashes, labels and biological units. Without assigning the same individual to two assays. |
| N3 · modeling | RHO and partial identification in coordination. The energy and RNA agents worked in parallel. Lysosomes evaluated the RPE | Definitions before the main calculations, subsets disjoint by position, separate calibration and uncertainty or descriptive limits. |
| N4 · critical | Separate reviewer, followed by integration by coordination | Another implementation of central calculations, search for leak and selection effects, complete replica of the extension in clean Git tree. |

The energy agents and RNA inherited the coordination model. Lysosomes' work used the profile `gpt-6.2-sol` with a high effort. The review used `gpt-6.3-astra` with extra-high effort. Coordination has not changed models for each action. Simple levels used direct routines. There was no purchase, hire or paid service requested. The internal cost of inference was not available for measurement.

Storage forecasts and analysis limits are in the respective protocols. RNA had forecast up to 1.1 GB of transfer and 6 GB of memory. The actual figures were 879,616,156 bytes of numerical data and a measured peak of 4.53 GiB. RPE had local reservation of 250 MB and received one TAR of 42,024,960 Bytes. Energy reserved 30 MB and used 377,383 bytes of external calculation sources. RHO and clinical work allowed up to 150 MB extra, including the 10,961,957-byte thesis and the 2,275,221-byte package. The transfer of RDS RPGR was not repeated. The complete Dryad set and ENA readings were out of the acquisition.

| Local protocol and records | What came after the inspection |
|---|---|
| [RHO and clinical](PROTOCOLS/CLINICAL_RHO.md) `1bfab8a` | A [scale amendment](PROTOCOLS/RHO_SCALES.md) `b1a9d0e` followed a partial reading of Scott and preceded matching to Manian. A [sensitivity](PROTOCOLS/RHO_SENSITIVITY.md) `daeb0f7` was planned with knowledge of the results, even though the plan was committed before the CSV. The previous clinical totals were known. |
| [Energy](PROTOCOLS/ENERGY.md) `4116579` | Scale audits `5f23b24` and Arr3 `4adb69c` after inspection. Feng's arm has been calibrated in this extension. No Feng results were counted as external testing again. |
| [RPE](PROTOCOLS/LYSOSOMES.md) `0d215f3` and `d39d4c4` | Selection criteria and controls before analysis. The comparison of other diseases is contextual, with sources and limits. |
| [Glia and RNA](PROTOCOLS/RNA.md) `aa2e810` | The main contrasts were deposited in `94efa8c`. Alternative SOX9/VIM, capture depth and omission of YAP files in `08ce139` After results. |

The protocols are retrospective and local. This chronology does not constitute blind public pre-registration. Sensitivity analyses were not used to change the outcome, denominator or direction of the main test.

## G5 to G8 · Incorporated objections

The [Opinion N4](ASSESSMENT.md), registered in `2049d15`, reviewed the extension to `17c6deb`. The reviewer knew the results. Control is computational, without independent human review. An [independent calculation](../../../scripts/phase5_ext/reviewer.py) read part of the primary sources and shared derivative entries declared.

1. **Transfer.** The review confirmed the 41 colony entries, 34 S2 missense substitutions and 800 predictions, without evidence of mixing positions. The biological dimension of independence is limited by the same laboratory, selection and denominators. A single low-trafficking substitution in the holdout prevents strong conclusions at this extreme.
2. **Influence.** Omitting FCCP reverses the order of the average errors in Arr3. In G8, combining alternative glial selection and omission of an organoid allows both signs. The two subsequent diagnoses are now at the beginning of their reports.
3. **Generalization.** The second reading confirmed 48 paired RPE contrasts and the overlapping limits in PIONEER. The interpretation does not separate etiology and donor where the design confounds them, does not extrapolate the enzymatic activity of the blood to the retina and does not identify clinical correlation between tasks.
4. **Reproduction.** Full execution in clean copy of commit `acb0b21` regenerated identical derivatives, including PDF, panel and the three figures. The record identifies the review tested. The closing documentation and its hashes are added separately. [Commands](REPRODUCE.md).

Validation decisions in each domain are in the [Continuity report](FINAL_REPORT.md). Failure to predict is a scientific result. A data block means the corresponding test has not yet been performed.
