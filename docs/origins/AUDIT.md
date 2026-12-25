# Retina Origins audit · historical edition

**December 25, 2026, UTC.** These identifiers refer to revisions actually examined before the English migration. This audit was written after the runs. Original commands, branch names and study IDs are preserved where needed to reproduce the historical record.

- **B** = `6b3f94ef48d62f6d7746a49dea36121e54333ad5`, main and remote HEAD, merging PR #7 after #6.
- **C** = `cbd57f5001061dcf41c8b9450b4448bd10935945`, questions, rules and control contract before the run. Literature, historical derivatives and parts of the data had already been seen. We claim no external preregistration.
- **R** = `bd6c3784eef3830c3cf47ab554cd8bb307aa75e0`, verified code and results with scientific corrections recorded.
- **T** = `3a46176e58827ad548b9a3c452f5ce530388f749`, technical review corrections and regression test. Only this audit was added between T and the final historical edition.

## Repository state and authorization

The workspace initially had no checkout. We cloned the specified repository and confirmed a clean tree. We checked the GitHub connector, `git ls-remote`, `git status -sb`, `git branch -r --no-merged main` and commit history. Nine branches included main. No remote branch had unmerged commits. PRs #1–7 were closed and none remained open. The other branches were `cursor/licenca-nao-comercial-6913`, `fase4/validacao-independente`, `fase5/continuidade-mecanismos`, `fase5/validacao-funcional`, `lab/matrix-v3`, `lab/matrix-v4-cientista`, `lab/retina-autonomous-v2` and `lab/retina-engine-v1`. References remained unchanged on recheck. This cannot reveal others’ unpushed work.

The checkout contained neither AGENTS.md nor a dedicated contribution guide. We reviewed README, LICENSE, LICENSE-DOCS, NOTICE, CITATION.cff, Matrix and Lab documentation and earlier phases. The connector and README identified a **public** repository despite its description as private. We prepared the delivery on local branch `lab/retina-origins` without publishing it, changing permissions or merging.

## Gates

| Gate | Status | SHA | Command or check and evidence |
|---|---|---|---|
| G0 | PASS | B, R, T | `git ls-remote origin HEAD 'refs/heads/*'`, PR search and `git diff --name-only 6b3f94e..3a46176`. Prior work preserved. Only four code/interface hashes changed in the inventory alongside new Origins entries. |
| G1 | PASS | B, R, T | Commands below. All three revisions reproduced Lab, Matrix, strict Matrix, 256 historical tests without omissions and seven numerical hashes. |
| G2 | PASS | R, T | `python3 -m retina_origins registry` and Records tests. 16 questions, 16 edges across nine compartments and 62 traceable source records. |
| G3 | PASS | C, R, T | `git show cbd57f5:docs/origins/PROTOCOLOS.md` and `python3 -m retina_origins panel`. Five protocols, each with three competing hypotheses, predictions and a decision. |
| G4 | PASS | R, T | Within F1 and F2, `python3 -m retina_origins verify`, eight external hashes checked, XLSX extraction, two S2 checks and tests for perturbation, grouping and file exposure. Independence limitations below. No external validation granted. |
| G5 | PASS | R, T | `python3 -m retina_origins run`. Mean and ridge with grouped validation, WT and between-arm comparisons, rank-deficient balances and set inclusion tested against marginal fractions. Causal discrimination remains indeterminate. |
| G6 | PASS | B, R, T | `git diff --exit-code 6b3f94e..3a46176 -- resultados docs/fase4 docs/fase5 manifests/matrix/studies` and Measurements tests. Negative transfers preserved and Chen still blocked. |
| G7 | PASS | R, T | `python3 -m retina_origins verify`, `cmp`, five Scientist audits, 21 new tests at T and `git diff --check 6b3f94e..3a46176`. Repeated in a clean virtual environment with no `python3 -m pip check` conflicts. |
| G8 | PASS | C, R, T | Independent adversarial review after C, corrections in R, technical review of R, fixes in T and rerun of checks. Findings and limitations below. |

**Outside G4 approval.** Without identifiers, biological independence across papers, batches or time points remains unknown. F3/F4 confirmation is BLOCKED. [Custody rules](../matrix/VALIDATION.md) require a genuine holdout, prior commitment, separate decision makers and separate accounts. No such holdout exists here. Computational reviewers cannot provide clinical or ethical approval.

## Execution and external sources

The first run without sources reproduced Lab and standard Matrix with four recalculations. Strict mode exited with code 2 and six Matrix tests were skipped. The [catalog](../matrix/CATALOG.md) identified OCT5k CC0, the earlier Rasti dataset and the Celeris example from ERGAssist. We obtained these through public author links and the release notebook for local checks without redistribution. The Rasti page requests citation of [Rasti et al.](https://doi.org/10.1109/TMI.2017.2780115). We assumed no permission to redistribute the TIFFs or animal example. The [OCT](../matrix/OCT.md) and [ERG](../matrix/ERG.md) inventories give URLs and SHA-256 values. We checked ZIP, RAR, 530 TIFFs in the defined order and PRAC1. No images, individual paths, credentials or identification keys were added.

Set OCT5K_ZIP, RASTI_ROOT and ERG_FILE outside Git as described in the [Matrix guide](../matrix/README.md). Use the [reproduction environment](REPRODUCE.md) and run these historical commands in Bash from the root of the referenced revision.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -m retina_lab verify
python3 -m retina_matrix verify
python3 -m retina_matrix verify --require-all --oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE"
for suite in lab campaigns matrix fase4 fase5 fase5_ext origins
do
  python3 -m unittest discover -s "tests/$suite" -v || exit 1
done
for id in rho-janela glia-cruzada energia-pulso estrutura-deriva
do
  python3 -m retina_matrix scientist audit "$id" --published || exit 1
done
python3 -m retina_origins verify
node --check retina_matrix/web/app.js
git diff --check 6b3f94e..3a46176
~~~

| Suite | B with sources | R with sources | T with sources |
|---|---|---| --- |
| Lab | 31 | 31 | 31 |
| Campaigns | 35 | 35 | 35 |
| Matrix | 100 | 100 | 100 |
| Phase 4 | 33 | 33 | 33 |
| Phase 5 | 24 | 24 | 24 |
| Extension | 33 | 33 | 33 |
| Origins | NA | 20 | 21 |
| Total approved | 256 | 276 | 277 |

The full outputs of `verify --require-all` in B, R and T had identical SHA-256, `45b707f18a9c4bd307e1df14b72e66ddbaa4c8efa001e0543c67dc346190138b`, with `skipped=[]`. Lab tolerance remained 1e−10. We checked the original `#origens` in headless Chromium via Playwright at 320, 390, 1024, 1280 and 1440 px. Five cards, fifteen hypotheses, PubMed links and navigation to and from `#cientista` were present. The page fit each viewport and no JavaScript errors appeared. The route honors Matrix authorization and checks the hash before serving summaries.

## Bibliographical Scope

This was a targeted search of unknown completeness. The [62 records](../../manifests/origins/sources.csv) include contextual studies, comments, a correction and versions that do not qualify as replications. We checked the 21 starting references and sought negative results, especially for F45L, V209M, F220C, oligomerization, trafficking, renewal, cones, lactate, CNG and PARP. We screened recent RHO results for relevance and checked PubMed XML CommentsCorrections by PMID. The ErratumIn/ErratumFor pair linked 37656622 to 39709606. See the [P3/P5 review](CONES_TRANSITION.md), [structural evidence](STRUCTURE.md) and [additional sources](SUPPLEMENTARY_SOURCES.md). Absence of an indexed link cannot exclude a correction. No purchases or requests to third parties were made.

- The conventional S02 URL for [Chen](https://pubmed.ncbi.nlm.nih.gov/42961938/) returned HTTP 403. The open PMC XML attempt returned 404. Neither proves the file is absent. No Light, Dark or abundance values from this table were read. The [earlier contract](../phase4/PROTOCOLS/RHO.md) remains intact.
- For [Dryad gxd25482w](https://doi.org/10.5061/dryad.gxd25482w) we obtained metadata and inventory v463784, improving on earlier access. Downloading README 4960375 returned HTTP 403. No individual series from the deposit was incorporated. Caruso data do not complete the ATP/NAD series.
- For P1 we checked Scott S2, Manian and hashes of the two S1 PDFs from McKee and Roushar and the tabular copy. Surface expression recalculation uses the Matrix contract without a complete new extraction of both PDFs. We compared Scott’s supplementary table and accessible figures with membrane and rod response studies. An abstract and its supplement cannot count as independent laboratories.

## Organization and independent review

Model and effort selection were available. No task-level prices established minimum cost. N0 used commands, hashes, spreadsheets and tests. Metadata work at N1 used gpt-6-luna with low effort. Interface and technical QA at N2 used gpt-6.2-sol at medium effort. Structural work, physiology and separate adversarial review at N3 used gpt-6.2-astra at high effort. Coordination integrated metabolism, RHO, statistics and implementation. No additional N4 was needed.

The independent N3 reviewer checked Scott’s 34 rows and verified ridge regression via least squares on an augmented matrix. The reviewer recounted XLSX columns, recalculated six electrical contrasts, three ONL contrasts and twelve isotopic differences, and compared 90 TIFF values against the CSV. Independent calculations used singular value decomposition for ranks and recomputed the glial contrast by animal and batch. Central values agreed. Interpretation changed in several respects.

1. Caruso’s vehicle description and STDV versus SEM required clarification. We recorded the conflict, retained sensitivity analysis on the spreadsheet scale and added Bonferroni intervals that narrow the conclusion across ages.
2. Two 0.01 percentage point differences fall within rounding error. We added a post hoc ±0.030 point diagnostic and retained the initial values. Caspase labeling suggests divergent pathways without establishing exclusive effectors.
3. [Sahaboglu’s](https://pubmed.ncbi.nlm.nih.gov/23392176/) double labeling directly challenges interpreting coincident peaks as cellular overlap. E15 now flags the indirect nature of bipolar stimulation.
4. We separated `manipulation_passed` from the primary verdict. Verification requires QC, successful manipulation, replay and the archived verdict. Structure and viability dynamics are imposed. One null control cannot estimate power.

The N2 technical review confirmed the numerical results at R and found that an isolated registry export could omit relation E01. At T, export requires IDs E01–E16 and a regression test covers omission. The three supporting documents and reproduction guide brought the integrity inventory to eight Origins documents. This audit followed that inventory and resolves the pending link. At T we reran six suites, 21 Origins tests, extraction, dashboard checks and five replays. With one thread and with `OPENBLAS_NUM_THREADS=2 PYTHONHASHSEED=29`, `cmp` confirmed byte identity between `python3 -m retina_origins run` and archived JSON. All 21 tests also passed in the isolated reproduction environment.

The original PR was not submitted. The reviewing agents did not author the implementation. This independence does not replace external laboratory review, clinical review or a human decision to promote evidence.
