# Observatory handoff

Base main `5182aff38d3d1c1f57e6bda351d10bae39f06864`. The Cycle 3 merge was `5463bc88d38e5bd947fa8e6dccdcd82361058c1c` in [PR 14](https://github.com/danielnepo1/retinitis-pigmentosa/pull/14). [PR 15](https://github.com/danielnepo1/retinitis-pigmentosa/pull/15) added the [sealed Cycle 4 preregistration](../CYCLE4_PREREG.md#L3) in `9f1b292`. Verify with `git log 5463bc8..5182aff --oneline` and `git diff --stat 5463bc8 5182aff`. This edition adds a reader and post hoc questions. No preregistration was amended.

30 December 2026 UTC · Local changes only. Start with the [report](README.md#L5), then the [five proposed tests](CAUSAL.md#L7), [arithmetic](ANALYSIS.md#L17) and [independent review](REVIEW.md#L9). The default example is GNAT2. Open the Virtual lab and choose **Same RNA, different causes** to see why the intact measurement matters.

## G0 · Audit and execution record

The clean checkout and remote `refs/heads/main` agreed before implementation and on recheck. `git log` shows the Cycle 4 commit and its merge above Cycle 3. `sha256sum -c manifests/discovery/cycle4.sha256` passed on the base checkout. Do that raw check at the original revision. The working edition uses the combined inventory below.

- [Lab](../../lab/README.md#L3) separates retrospective derivatives from paired synthetic experiments. [Matrix](../../matrix/README.md#L3) has an assay bench and [Scientist](../../matrix/SCIENTIST_V4.md#L1) replays sealed F1 studies. Those entry points remain available. No new autonomous campaign, molecular design, participant, payment or original-data download was needed.
- [Origins](../../origins/SCIENTIFIC_REPORT.md#L11) already separated trafficking from functional readouts, different tissues and alternative causes of photopic response. [Discovery](../README.md#L3) retained the failed D01 forecast, open composition problem and cell classification work. [Cycle 3](../CYCLE3.md#L31) already established the change of rank. [Cycle 4](../CYCLE4_PREREG.md#L3) sealed two still-blocked protocols. The new analysis asks which comparisons depend on the choice of comparator and what independent measurements could discriminate causes.
- The base had no Observatory implementation. Search the base with `git ls-tree -r --name-only 5182aff | grep -Ei 'astra|observatory'` and `git grep -in astra 5182aff -- '*.md'`. Astra was reported as a worker model in [earlier runs](../../origins/AUDIT.md#L79). No separate Astra binary, Python package or callable research plugin was identified in this environment. The new readers require no model at runtime.
- N0 used deterministic code for joins, hashes, sensitivity calculations and tests. N1 used targeted PubMed metadata and ClinicalTrials.gov lookups. N2 used PMC excerpts, the existing indexes and code for source reconciliation. N3 integrated the scientific outputs, Matrix, browser tests and export. The coordinator's precise model and effort and the connectors' internals were not exposed as selectable run settings. No separate low or medium worker was started for these tasks.
- N4 used three parallel workers with the selectable `gpt-6.3-astra` profile and `persistent` effort, the highest listed effort for that profile in this session. One examined the arithmetic, one developed causal alternatives and one attacked the results independently. This describes the actual worker requests. It says nothing about internal routing, price, relative model performance or a product named “Astra Max”. The reviewer shared the workspace and model family, used a separate implementation, and did not serve as an external or human reviewer.

### Six cooperating functions

| Function | Inputs, implementation and output | Boundary |
|---|---|---|
| A · Literature | [Import record](../../../manifests/discovery/observatory/import.json#L8), [paper and registry index](../../../manifests/discovery/observatory/sources.json#L1) and four prior indexes → [identifier checks](../../../retina_discovery/observatory.py#L35) and [40 records](../../../manifests/discovery/observatory/evidence.json#L1) | Curated retrieval. No ongoing crawler, autonomous full-text interpretation or copying of restricted sources. |
| B · Pattern discovery | [Six pinned inputs](../../../retina_discovery/observatory_analysis.py#L14) → exhaustive label subsets, comparator bounds and fixed-reference mixture checks | F2, deterministic sensitivity. No calibrated uncertainty, exploratory p-values or replication claims. |
| C · Causal investigation | [Five typed graphs](../../../manifests/discovery/observatory/hypotheses.json#L1) → [acyclicity checks](../../../retina_discovery/observatory.py#L78) and candidate falsifiers | Edges are proposals. Common causes, competing explanations and non-identifiability appear explicitly. H1–H5 are local names. |
| D · Virtual lab | Existing D01, D03 and assay derivatives, [F1 bias model](../../../retina_discovery/observatory_analysis.py#L174) and [H3 finite populations](../../../retina_discovery/observatory_design.py#L13) → scenario and prediction comparisons | Aggregate selections, exact synthetic means and floating log ratios. No dose, prognosis, biological simulation calibration or real time threshold. |
| E · Scientific red team | [Standalone reviewer](../../../scripts/observatory_review.py#L34) → [arithmetic, narrower null and design objections](REVIEW.md#L99) | Independent calculation from the same public aggregates. External source measurement errors remain unknown. |
| F · Visual intelligence | [Read-only route](../../../retina_matrix/server.py#L112) → [Matrix tab](../../../retina_matrix/web/app.js#L770), [six views](../../../retina_matrix/web/observatory.js#L134) and [offline export](../../../scripts/observatory_export.py#L13) | Original layer schematic with SVG units. No registered image, segmentation or spatial measurement inferred from dissociation. |

## Verification by mission gate

The mission numbers in this table are distinct from the frozen Discovery G4 and G6 experiments. **Both experiments remain blocked.** See [the original ledger](../CYCLE4_PREREG.md#L217).

| Gate | What was actually checked | Limit or decision |
|---|---|---|
| G1 | Chromium rendered the public share through its final caveat after a preview-only HTTP response. Three stable normalized readings, 6,005 characters, 18 ordered PMIDs and five resources are recorded in [the receipt](../../../manifests/discovery/observatory/import.json#L8). | Complete visible exchange only. There was no hidden account access. The receipt preserves the digest and leads without republishing the conversation. |
| G2 | PMID, DOI, authors and journal metadata checked through PubMed. [38 papers and one registry](README.md#L28) reconciled to local identifiers. 13 shared citations matched at least one index. | 24 PMC bodies available for targeted extraction. 14 papers relied on abstracts and local citations where indicated. Six body requests failed after retry. Supplement access, rights and completeness vary. |
| G3 | Checked unit and design fields, published denominators where available, reference links, pooled mouse selections, shared accessions, mouse age summaries, donor medians and RPE thresholds. [Reuse audit](REVIEW.md#L152). | All four P21 mice recur. TREM2 RNA also reuses GSE183206. Some independent sample counts are unresolved. Trial follow-up groups overlap. |
| G4 | Deterministic F2 calculations, adversarial shifts, negative and identity controls, synthetic bias cases, H3 equal-weight counterexample, D01 error versus zero and Cycle 4 synthetic replay ran. [Thresholds](ANALYSIS.md#L80). | No unfiltered droplet replay or independent cohort. Biological D02, Chen S02 and the OCT-980 response matrix are unavailable. |
| G5 | All five proposed tests have competing mechanisms, directed graphs and failure criteria. [Review of H1–H5](REVIEW.md#L136). | No causal edge is proved here. Graph validity cannot establish identification. |
| G6 | Exercised gene, structure and layer navigation, evidence dialogs, PMID links, graphs, coverage failures, contrasts, timing and export data. [Browser assertions](../../../tests/observatory/browser.py#L22). | Chromium at 390 and 1440 CSS pixels and a disconnected 320 pixel export. No physical iPhone, Safari or volunteer evaluation. |
| G7 | Twelve unittest suites, five project verifiers, 59 claim recalculations, four published Scientist audits, byte comparison of the sealed synthetic bench and three browser programs. Counts below. | Six original-input tests and three Matrix recomputations skipped. |
| G8 | The review worker independently recalculated the core claims, tested invalid inputs and challenged every hypothesis. [Limits](REVIEW.md#L192). A separate follow-up calculation checked the added H3 example below. | Internal computational review only. No independent external retrieval, new held-out data, human peer review or clinical validation. |

### Additional F1 design check

The reviewer separately reproduced the count, census, predicted, captured, standardized and identity fields in [OBS-H3-F1](../../../retina_discovery/observatory_design.py#L50). The two non-null scenarios have matching pooled values but different subtype counts and stratum means. At common weights both show a G/P shift of −1 log₂. The intact G shifts are −1 and zero. The constructed census includes the captured units. This demonstrates ambiguity without supplying an independent prediction test ([table](README.md#L38)). A future test needs independent measurements, a locked prediction, separately observed outcomes and support in each stratum ([H3](CAUSAL.md#L105)).

## Reproduce from this edition

Use Linux x86-64, CPython 3.12.14, glibc 2.41 and the [unified package pins](../../../ENGLISH_EDITION.md#L5) outside the checkout. The run used a virtual environment with system packages visible and `pip check`. Chromium 156.0.8078.79 and Playwright 1.62.0 were available for browser tests. Do not overlay `scripts/requirements.txt`. No new dependency or external model is needed for the numerical work. Use loopback for the browser checks.

~~~bash
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
export RETINA_HOME="$(mktemp -d)"
sha256sum -c manifests/discovery/observatory.sha256
python -m retina_discovery.observatory
python -m retina_discovery.observatory_analysis | sha256sum
python -m retina_discovery.observatory_design | sha256sum
python scripts/observatory_review.py | sha256sum
for suite in phase4 phase5 phase5_ext lab campaigns matrix origins english discovery consultation cycle4 observatory
do
  python -m unittest discover -s "tests/$suite" -v
done
for module in retina_english retina_lab retina_matrix retina_origins retina_discovery
do
  python -m "$module" verify
done
python .claude/tools/retina_claims.py
for id in energia-pulso estrutura-deriva glia-cruzada rho-janela
do
  python -m retina_matrix scientist audit "$id" --published
done
python -m retina_discovery.c4_prereg_bench | cmp - manifests/discovery/cycle4/prereg_bench.json
python -m retina_discovery.c4_prereg_bench --verify
python tests/matrix/browser.py
python tests/consultation/browser.py
python tests/observatory/browser.py
git diff --check
~~~

The three complete UTF-8 stdout streams include a final newline. None draws random numbers. Python hash seeds were varied as a determinism check for the analysis.

| Output | SHA-256 |
|---|---|
| Pattern and bias analysis | `f3953d1ab80beebd9e3ab2d84042d0a712fcf5cf1abea8c118dfaf65953c424c` |
| H3 design test | `645e19a615d13f9556ab12913c43c680a69751cd594cb58d46a079c529e040f2` |
| Independent reviewer | `6ccb773421c9e951eec399b6dc8a9f94515e69d219335ef5a212aabc6724ff08` |

### Results and failure handling

- Suite counts in command order were 33, 24, 33, 31, 37, 102, 21, 9, 76, 9, 26 and 27. **428 discovered, 422 passed, six skipped**. All six skips depend on missing `OCT5K_ZIP`, `RASTI_ROOT` or `ERG_FILE`. Matrix recomputed rho, energy, tissue and progression, skipping OCT, automatic OCT and ERG. There was no strict original-data replay.
- English verified 235 tables and 164,533 rows. Lab matched equivalent historical summaries and identical current trajectories and reanalyses. Origins replay passed. Discovery verified ten events, D01 REFUTED, D02 BLOCKED and incomplete cone checks. All 59 registered claims and four published Scientist audits passed. The original 19 synthetic bench cases reproduced byte for byte. Zero of 16 screened cohorts qualified.
- Matrix mobile Canvas and desktop WebGL checks passed. Hosted and portable consultation guides passed at 320 and 1280 pixels. On a repeat run, an old test collected the previous print heading before the new guide finished rendering. The [browser check](../../../tests/consultation/browser.py#L60) now waits for the intended guide’s first choice before comparing both headings. The guide code is unchanged. Observatory browser tests passed as described for mission G6, including all 33 gene choices, the layer and structure menus, all 40 record dialogs and a JSON export. The environment denied direct `file:` navigation. The offline test used the actual exported bytes in a disconnected Chromium page and failed on any HTTP request. Local-file launch and external link destinations were not tested by that check.
- [The new overlay](../../../retina_discovery/revision.py#L208) pins the previous receipt and enumerates seven replacements and 20 newly covered paths. Among the latter are 19 new files and one previously unlisted consultation regression test. [The receipt test](../../../tests/cycle4/test_prereg.py#L12) now checks the Cycle 4 delta at its own edition and the active hashes for superseded paths. [New tests](../../../tests/observatory/test_atlas.py#L1) also reject wrong levels, orphan references, cycles, coverage loss and unsafe paths. Historical result, protocol and negative-record files are unchanged. Check the [27 entries](../../../manifests/discovery/observatory.sha256#L1) against a separately trusted copy before relying on them. A local checksum alone is no independent timestamp.

### Open, export or extend

Run `python -m retina_matrix serve --port 3000 --external-worker`, then [open Observatory](http://127.0.0.1:3000/#observatory). Keep the server private. Run `python scripts/observatory_export.py ../Observatory.html` with a fresh outside path for an offline copy. It embeds the same evidence, SVG, controls and numerical outputs. Visiting the external citations still requires internet access. See [rights](../../../NOTICE#L6). The registry status is dated, not a live feed.

To reconcile a separately authorized public text or Markdown export containing PubMed URLs or explicit PMID markers, run `python -m retina_discovery.observatory --check-share < ../public-share.md`. This optional check reports missing, extra or reordered IDs and returns nonzero on mismatch. It stores no input and cannot compare prose, authenticated history or a PDF. Do not add exports, credentials, patient information or restricted data to Git.

**Next decision.** Secure independently held inputs for the [sealed G4 and G6 rules](../VERIFY_CYCLE4.md#L68) before any new biological calculation. For H3, preregister the paired comparison separately and set equivalence margins, error budgets, exclusions and multiplicity using disjoint calibration. Preserve failures and abstentions with a new identifier. Do not reuse the exposed cohort to claim replication. No new therapeutic efficacy, general cure or clinical threshold was evaluated.
