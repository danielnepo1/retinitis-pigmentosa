# Retinitis Pigmentosa Research Library

**24 December 2026** · Research on vision preservation, regeneration and functional recovery.

[English edition and reproducibility](ENGLISH_EDITION.md) · [Retina Lab](docs/lab/README.md) · [Campaigns](docs/campaigns/README.md) · [Matrix](docs/matrix/README.md) · [Scientist](docs/matrix/SCIENTIST_V4.md) · [Origins summary](reports/Retina-Origins-summary.pdf)

To run Matrix locally on Linux with Python 3.12, start at the repository root.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r retina_matrix/requirements.txt
python -m retina_matrix verify
python -m retina_matrix serve --port 3000
~~~

The single reference environment where Origins, Scientist, and all 8 suites pass cleanly is CPython 3.12.14 on Linux x86-64 glibc 2.41. The repository pin is [`.python-version`](.python-version). Install the unified dependencies for every suite, including `tests/phase5` and `tests/phase5_ext`:

~~~sh
python -m pip install -r retina_matrix/requirements.txt -r scripts/phase5/requirements.txt -r retina_lab/requirements.txt
~~~

Do not combine `scripts/requirements.txt` (`h5py==3.16.0`) with `scripts/phase5/requirements.txt` (`h5py==3.15.1`).

Open the [Retina Lab homepage](http://127.0.0.1:3000/) or jump directly to [Matrix](http://127.0.0.1:3000/#anatomy). For historical commands and exact reproduction of archived results, run `python3 -m retina_english restore ../original` from the repository root and follow the original instructions in the restored directory.

## Retina Observatory · Evidence atlas

[Open the atlas in Matrix](http://127.0.0.1:3000/#observatory) · [Research report](docs/discovery/observatory/README.md) · [Five causal hypotheses](docs/discovery/observatory/CAUSAL.md) · [Independent review](docs/discovery/observatory/REVIEW.md) · [Handoff and verification](docs/discovery/observatory/HANDOFF.md)

Select **GNAT2** and open **Virtual lab** to change comparator weights. The Gnat2 shift was lower than either comparator across the same overlapping mouse selections. Adding mixed calls reversed the ordering of the comparators themselves. [Explore the arithmetic and what could overturn it](docs/discovery/observatory/ANALYSIS.md). D02 and the Cycle 4 biological tests remain blocked. No clinical inference.

Run `python -m retina_discovery.observatory` for the offline inventory check and `python scripts/observatory_export.py ../Observatory.html` for a standalone copy. Keep the research server private.

## English consultation guides · pilot edition

Start with [everyday vision](http://127.0.0.1:3000/#vision), [genetic testing](http://127.0.0.1:3000/#genetics) or [treatment evidence](http://127.0.0.1:3000/#treatment). Use **Present** for a short discussion and **Print handout** for a take-home summary. Audio is local, with English transcripts. Guide links carry no patient data. A private preview requires the owner's account.

The guides use fictional scenarios and published group findings. No volunteer results have been collected. See [the pilot protocol](docs/consultation/PILOT.md), [offline facilitator worksheet](docs/consultation/Facilitator.html) and [implementation notes](docs/consultation/README.md). Keep patient data out of the site, repository and pilot. Use the educational export for a supervised session. Never expose the research server publicly.

## Retina Discovery · a prediction that failed across two mouse models

[Open Discovery in Matrix](http://127.0.0.1:3000/#discovery) · [Study and reproduction](docs/discovery/README.md) · [Results](docs/discovery/RESULT.md) · [Independent calculation](docs/discovery/REVIEW.md) · [Checkpoint](docs/discovery/CHECKPOINT.md)

A prediction frozen on rd10 retinal RNA at postnatal day 24 gave −2.291 log₂ units for the rod-to-cone transcript contrast in P23H at day 18. The observed contrast was −0.276. A zero prediction had lower absolute error. This retrospective comparison leaves the cause unresolved. Discovery links the study to competing explanations, the Origins evidence, a four-scale schematic atlas, an experimental rhodopsin trace and the measurements needed next. No clinical validation.

[Cycle two](docs/discovery/CYCLE2.md) is an exploratory F2 reanalysis of relative RNA within captured photoreceptor classes in rd10 mice. The rod panel was lower across checks. The strict cone comparison lacked enough captures. [D02 remains open](docs/discovery/COMPOSITION.md) pending independent cell counts and controls for capture bias.

Run `python -m retina_discovery verify` and `python -m unittest discover -s tests/discovery` with the environment above. The original eight suites retain their historical scope.

## Retina Origins · causal investigation

[Scientific report](docs/origins/SCIENTIFIC_REPORT.md) · [16 questions](docs/origins/QUESTIONS.md) · [Causal map](docs/origins/CAUSAL_MAP.md) · [Protocols](docs/origins/PROTOCOLS.md) · [Reproduction](docs/origins/REPRODUCE.md) · [Audit](docs/origins/AUDIT.md)

Five retrospective comparisons examine RHO function, disc renewal, secondary cone loss, RPE metabolism and reversibility. The data illustrate the limits of a shared explanation. In rd1, for example, two markers peaked on the same day without apparent colocalization. The **Causal investigation** section of Matrix (`#origins`) shows competing predictions and identifies missing measurements. For research only.

## Phase 5 · Follow-up to functional validation

[**Updated report and decisions**](docs/phase5/continuation/FINAL_REPORT.md) · [PDF summary](reports/Phase5-continuation.pdf) · [Updated offline panel](Dashboard-phase5.html) · [Inventory of 70 items](docs/phase5/continuation/FINAL_STATUS.csv) · [Reproduction](docs/phase5/continuation/REPRODUCE.md) · [Assessment](docs/phase5/continuation/ASSESSMENT.md) · [Pending access and drafts](docs/phase5/continuation/PENDING_ACCESS.md)

In the Scott dataset, nine of 23 rhodopsin substitutions with trafficking ≥0.70 had a light response below 0.70 in a yeast assay. At 20 positions in another panel, the expanded model made larger prediction errors than the simple mean. The primary test still awaits Chen’s Dataset S02. This update adds joint retinal metabolic measurements, 21 organoids from two additional studies, analyses of human RPE, ASCL1 and YAP, and an audit of transplantation and optogenetic outcomes.

The [negative results register](docs/phase5/continuation/NEGATIVE_RESULTS.md) records the limitations of each finding. The updated dashboard includes earlier editions. Historical files are available below.

## Phase 5 · Functional validation and mechanisms

[**Research report and decisions**](docs/phase5/FINAL_REPORT.md) · [Three-page summary](reports/Phase5-summary.pdf) · [Offline Panel](Dashboard.html) · [Reproduce](docs/phase5/REPRODUCE.md) · [Negative results](docs/phase5/NEGATIVE_RESULTS.md) · [Pending access](docs/phase5/PENDING_ACCESS.md)

In an external test of 102 RHO substitutions, including the YC-001 response did not improve prediction. Testing light signaling still requires the Chen table. We analyzed RPGR organoids, compared IDUA in two atlases and tested energy models against experimental measurements. The [inventory](docs/phase5/FINAL_STATUS.csv) preserves earlier decisions. Expand **Phase 5** in the dashboard to explore the evidence and proposed links across eight pathways.

## Phase 4 · Validation and limits of hypotheses

[**Five-axis report**](docs/phase4/FINAL_REPORT.md) · [Executive PDF Summary](reports/Phase4-summary.pdf) · [RHO](docs/phase4/RHO.md) · [Reproduce and verify](docs/phase4/REPRODUCE.md) · [Negative results](docs/phase4/NEGATIVE_RESULTS.md) · [Pending access](docs/phase4/PENDING_ACCESS.md)

For 119 RHO substitutions, separating the positional background from the effect of the amino acid substitution did not improve prediction of surface expression over the composite score. Light signaling remained untested in this phase. Four pooled PRPF31 libraries allowed us to examine expression by cell class, with insufficient replication across donors. Access restrictions still prevent the RUSH2A analysis. Earlier versions of the dashboard and reports remain available.

## Phase 3 · Simulations and pattern search

[**Read Phase 3 report**](reports/Phase3.pdf) · [Findings and limitations](findings/README.md) · [Simulations](simulations/README.md) · [96-gene atlas](mutation-atlas/README.md) · [Mathematical patterns](mathematical-patterns/README.md) · [Reproduce and verify](validation/phase3.md)

We simulated ten hypotheses and five combinations at three stages. **None demonstrated a cure.** Among the ten, H05 ranks first for investigating the molecular cause in the eligible USH2A subgroup. H01 examines cone preservation across genotypes. For advanced loss, H10 targets assisted function and H09 explores cell replacement. Rankings depend on assumptions about duration and safety.

Of **96 genes** examined, 73 had RP variants under the strict filter, 46 contributed to 480 matched pairs and eight had enough data for spatial tests. Four showed clustering. None showed confirmed regular periodicity. A [rhodopsin analysis](findings/README.md) separates the contributions of protein position and amino acid substitution to cellular trafficking.

In the [offline dashboard](Dashboard.html), expand **Phase 3** and choose **Priorities**, **Simulations**, **Variants** or **Patterns**. In Simulations, compare H01 in the intermediate stage under persistent or transient effects or with an additional cost. In Variants, choose RHO and select a protein range to open ClinVar records.

## Earlier collections and cross-study analyses

[Five-page report](reports/Cross-study-analysis.pdf) · [Ten research questions](hypotheses/README.md) · [Organoid analysis](gene-expression/README.md) · [Limits and negative results](negative-results/README.md) · [Reproduction](validation/README.md)

[Download dashboard](Dashboard.html) · [Initial summary](Summary.pdf) · [Mechanisms](docs/mechanisms.md) · [Analysis and hypotheses](docs/analysis.md) · [Method and sources](docs/method.md)

## What's the conclusion?

There is no proven cure for all forms of retinitis pigmentosa (RP). RP encompasses several genetic conditions. In people with inherited retinal dystrophy, confirmed mutations in both copies of **RPE65** and enough viable retinal cells, voretigene neparvovec (Luxturna) improved mobility in dim light. The indication applies to this specific dystrophy. The evidence does not establish that degeneration has stopped permanently. [Letter from Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/sangue/terapias-avancadas/ensaios-clinicos-autorizados/cartas-de-aprovacao/carta-de-aprovacao-luxturna.pdf/@@download/file) · [Randomized trial](https://pubmed.ncbi.nlm.nih.gov/28712537/) · [Follow-up](https://pubmed.ncbi.nlm.nih.gov/33798654/)

**Hypothesis prioritized for investigation.** When RP begins in rods and functional cones remain, is it possible to reduce the loss of central vision by protecting the cones from metabolic and oxidative stress and treating the primary cause? The evidence in animals justifies the question. The additional benefit and safety of this combination in humans have not been demonstrated. [Grounds and criteria for disproving the hypothesis](docs/analysis.md)

## What changed with the cross-study?

**A signal that did not generalize.** In RP2 and PRPF31 organoids, only CLRN1 and STAT3 showed consistent directions of change across eight comparisons with different references and a minimum expression of 1 CPM. Raising the minimum excluded CLRN1. In dominant RDH12 disease, CLRN1 decreased and STAT3 varied across subgroups. The [analysis](gene-expression/README.md) illustrates why cell type and stage matter before proposing an intervention. Culture replicates do not represent independent patients.

**Research priorities.** [H01](hypotheses/README.md#h01) asks whether glucose and lactate use can identify cones that could still recover. [H09](hypotheses/README.md#h09) requires functional integration of new cells in advanced disease. [H10](hypotheses/README.md#h10) examines the remaining capabilities of a circuit that survived degeneration. Each requires a different measure of success.

| To investigate | Content |
|---|---|
| [Literature](literature/README.md) | 26,169 unique PubMed records after deduplication by PMID, 20 flagged as retracted. See [expansion](literature/index.csv) and [filters](literature/queries.tsv). |
| [Mechanisms](mechanisms/README.md) | 184 genes across the initial atlas, pathway components and comparators. [Catalogue with HGNC, Ensembl and ClinVar](mechanisms/genes.csv). |
| [Other diseases](other-diseases/README.md) | 18 comparisons between areas. The [36 selected trials](other-diseases/trials.csv) add 11 NCTs to the initial 330, totaling 341. |
| [Gene therapy and RNA](gene-therapy/README.md) | How to interpret results of RPE65, RPGR, PDE6A, USH2A and the precedent of other diseases. |
| [Cell regeneration](cell-regeneration/README.md) | Müller glia, regenerative animals, organoids, integration and assisted vision. |
| [Substances](compounds/README.md) | 27 charts with model, outcome, risks, unfavorable evidence and references. |
| [Gene expression](gene-expression/README.md) | 105,073 input cells in two healthy atlases and five series of human models. |
| [Cross-study analysis](cross-study-analysis/README.md) | Overlaps across 12 conditions, 2,837 pathway tests and a network with 253 nodes and 393 connections. |
| [Hypothesis](hypotheses/README.md) | Questions with evidence, rival explanations, originality and falsification criteria. |
| [Controls](negative-results/README.md) | 11 examples distinguishing demonstrated effects, uncertainty, harm and pending results. |

## How to explore

Download and open [Dashboard.html](Dashboard.html) in a JavaScript browser. In **Map**, search H02, choose CLRN1 and click **Open expression**. Open the details of the healthy retina and organoids to compare signals. In **Controls**, search RPGR to check the primary result. The search works locally. Internet access is needed only to consult the original sources. Use **A+**, **A−** and **Dark mode** to adjust the reading. If the viewer does not execute the panel, open the downloaded file directly. You can also read Markdown texts and CSV tables.

### Preserved initial collection

| To explore | File | Coverage |
|---|---|---|
| What each study supports | [Evidence sheets](data/evidence.csv) | 38 selected syntheses with limits and sources |
| Gene and biological process | [Atlas](data/atlas.csv) and [mechanisms](data/mechanisms.csv) | 98 entries of ORPHA 791 in 13 editorial groups, including two candidates |
| Other syndromes and functions | [Orphanet associations](data/genes_orphanet.csv) and [Gene Ontology](data/functions_go.csv) | 151 associations, 140 symbols and 131 protein records |
| Find a paper | [PubMed Index](data/publications.csv) | 18,829 distinct PMIDs with nine retraction marks |
| Check a trial and its articles | [Studies](data/studies.csv) and [links](data/links.csv) | 330 NCTs and 672 NCT-PMID pairs |
| Audit results | [Primary](data/primary_outcomes.csv) and [values per group](data/values_by_group.csv) | 91 primary outcomes in 41 records with deposited results |
| Check selection | [Screening of completed randomized trials](data/screening_randomized.csv) and [counts](data/counts.json) | 36 records, 28 with retinal focus |

**How to read the evidence.** See entry E18 on RdCVF. The [linked study](https://pubmed.ncbi.nlm.nih.gov/41769936/) measured cones in mice. The [PRODYGY trial](https://clinicaltrials.gov/study/NCT05748873) initially assesses safety in humans. The connection explains the hypothesis. It does not demonstrate improved vision in humans.

## Limits and privacy

This index is a selected collection. It does not cover every study or include every full text. The summaries draw mainly on abstracts, registry data and official documents. The project contains no individual patient data, prescriptions, personal prognoses or clinical validation of the hypothesis. Study status can change, and the repository does not update automatically.

This repository is public and contains only public research information. Do not include reports, personal sequences, names or medical records in Git history. See [initial method](docs/method.md) and [expansion validation](validation/README.md).
