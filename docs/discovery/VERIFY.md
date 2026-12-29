# Cycle 3 verification · v1 · 28 December 2026 UTC

Isolated clone at `baa4b3947c3aba157a94c667d43bb94c0d861bdf`.
`git ls-remote origin HEAD refs/heads/main` returned this SHA twice. `git log -5 --oneline`
shows #13 at HEAD and #12 at 99ef684, with tips f9ebfda and 07ef285.
GitHub search for is:pr sorted by creation returned closed and merged #13 (05:34:24 UTC)
and #12 (04:49:22 UTC), 27 December. No later main commits at the last check.
The Cycle 3 runs were recorded in the isolated working tree. See [selected command output](cycle3/audit/RUNS.txt). No assertion of independent custody.

## Gate log

| Gate | Status | Command or observation | Output and reason |
|---|---|---|---|
| G0 | PASS | Git queries above, GitHub PR metadata, baseline python3 -m retina_discovery verify | PASS, 7 events, D01 REFUTED. Reviewed instructions, inventories, history, negative registers and [input hashes](../../manifests/discovery/cycle3/provenance.json#L1). |
| G1 | PASS | inspect, analyze, cmp and replay block below | 26,078 × 35,264. D03 and E1 exact bytes. Independent arithmetic max error 2.221×10⁻¹⁵ or less. |
| G2 | PASS | python3 -m retina_discovery.c3_scout --inputs ../inputs/scout | 16 candidates, 195 verified responses, 693 runs, 555 BioSamples. Targeted screen, Atlas 403. |
| G3 | PASS | c3_regional, cmp and c3_regional_review.py | 24 + 24, span 0.09886306647. Independent discrepancy ≤9.10×10⁻¹³ CPM and ≤2.77×10⁻¹⁵ for other values. |
| G4 | BLOCKED | python3 scripts/c3_sources.py ../inputs | PASS for nine files, eight runs, four samples and two workbooks. No suitable matched background or orthogonal labels. Correction SKIPPED. |
| G5 | PASS | c3_bench, cmp and c3_bench_review.py | Five designs, 25 grids, nine precision cases, two BLOCKED envelopes. [Minimum study](cycle3/D02.md#L96). Empirical decision BLOCKED. |
| G6 | BLOCKED | python3 -m retina_discovery screen D02 and C3-COHORTS | Historical gate BLOCKED and no eligible independent reserve in expanded review. No external test or registration. |
| G7 | PASS | Verification, local replay, regression, negative cases and arithmetic review below | Offline scope. Six original-input Matrix tests SKIPPED, strict recalculation BLOCKED. |
| G8 | PASS | git diff --check, sha256sum, local patch application check | [Report](CYCLE3.md), [handoff](cycle3/HANDOFF.md) and separate Portuguese owner brief. No outbound action. |

## Environment and checks

From the project root on Linux x86-64 glibc 2.41, CPython 3.12.14 as pinned.
[Installed versions](../../manifests/discovery/cycle3/provenance.json#L27). No Python optimization.
The [Lab reference](../../results/lab/reference.json#L4) used 3.12.3/glibc 2.39. This run
used its approved equivalent-summary path. No new exact replay on that older runtime.
The [Scientist edition](../matrix/SCIENTIST_V4.md) uses 3.12.14/glibc 2.41.

~~~sh
python3 -m venv ../venv
. ../venv/bin/activate
python3 -m pip install -r retina_matrix/requirements.txt -r scripts/phase5/requirements.txt -r retina_lab/requirements.txt
export RETINA_HOME=$(mktemp -d) PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export PYTHONHASHSEED=1 MPLBACKEND=Agg
python3 -m retina_english verify
python3 -m retina_lab verify
python3 -m retina_matrix verify
python3 -m retina_origins verify
python3 -m retina_discovery verify
python3 -m retina_discovery screen D02
python3 -m retina_discovery sensitivity D03
for suite in phase4 phase5 phase5_ext lab campaigns matrix origins english discovery consultation
do python3 -m unittest discover -s "tests/$suite" -v || exit 1; done
for id in energia-pulso estrutura-deriva glia-cruzada rho-janela
do python3 -m retina_matrix scientist audit "$id" --published || exit 1; done
python3 .claude/tools/retina_claims.py
sha256sum --quiet -c manifests/discovery/cycle3.sha256
git diff --check
~~~

| Check | Observed result |
|---|---|
| English | PASS · 235 tables and 164,533 rows |
| Lab | PASS · historical A/B/C summaries atol 10⁻¹⁰, current trajectories and reanalyses identical, distinct code IDs |
| Matrix | PASS · edition integrity, rho, energy, tissue and progression recomputed. oct, oct_auto and erg SKIPPED. No OCT5K_ZIP, RASTI_ROOT or ERG_FILE here. No --require-all claim. |
| Origins | PASS · 5 campaigns, 16 questions, 16 edges, replay PASS |
| Discovery | PASS · 10 linked events, 40 topics, D01 REFUTED, D02 BLOCKED, D03 REPORTED, incomplete cone checks. D04 is the retrospective reference annex. |
| Screen and sensitivity | PASS · historical D02 gate BLOCKED. D03 rod stable, cone incomplete, primary S −0.043107 and −0.961819. Stored records only. |
| Unit suites in command order | PASS · 33, 24, 33, 31, 37, 102 (6 skipped), 21, 9, 76, 9. Total 375 discovered, 369 passed. |
| Published Scientist audits | PASS for each ID above. F1 only. |
| Claims | PASS · 54/54 existing claims. New subset and reference table checks are in [test_cycle3.py](../../tests/discovery/test_cycle3.py#L90). |
| Integrity | PASS · 54 entries in the local receipt, plus two audit documents in the GitHub edition. [Historical inventory checks](../../retina_discovery/revision.py#L8) plus closed additions. |

The six Matrix skips are local views, original ERG, full OCT geometry, TIFF reconstruction,
manual CSV and original volumes. Missing inputs were never replaced. Raw first and second Discovery
checksums represent earlier distributions. Verify them through the pinned layers. Comparing all old
code entries directly to the current tree would disregard the changes already reviewed in #13.

## Replay with external files

Set d to the external input directory. The four original archives were retrieved via curl -fsSL from
[the original URLs](../../manifests/discovery/d03_sources.json#L9) and [regional URLs](../../manifests/discovery/cycle3/regional.json#L8)
with their published filenames. For metadata use the exact URLs and filenames in
[ambient.json](../../manifests/discovery/cycle3/ambient.json#L7) under d and the HTTP 200 entries in
[cohort_sources.csv](../../manifests/discovery/cycle3/cohort_sources.csv#L1) under d/scout, named by
the id column. Keep those files outside Git. Live catalogs and HTML can change. A different hash
requires a separate review. Do not overwrite historical receipts. The following checks ran locally.

~~~sh
set -eo pipefail
d=../inputs
h=$d/GSE183206_aggr_filtered_counts_matrix.h5
m=$d/GSE183206_series_matrix.txt.gz
c=manifests/discovery/cycle3
python3 -m retina_discovery inspect D03 --input "$h"
python3 -m retina_discovery analyze D03 --input "$h" | cmp - manifests/discovery/d03_result.json
python3 -m retina_discovery analyze D03-E1 --input "$h" | cmp - manifests/discovery/selectivity.json
python3 scripts/d03_review.py --input "$h" --metadata "$m"
python3 -m retina_discovery.c3_singlecell "$d" | cmp - "$c/singlecell.json"
python3 -m retina_discovery.c3_discordance "$d" | cmp - "$c/discordance.json"
python3 scripts/c3_discordance_review.py "$d"
python3 scripts/c3_subsets.py "$d" | cmp - "$c/subsets.json"
python3 scripts/c3_sources.py "$d"
python3 -m retina_discovery.c3_regional "$d" | cmp - "$c/regional.json"
python3 scripts/c3_regional_review.py --input-dir "$d"
python3 -m retina_discovery.c3_scout --inputs "$d/scout"
python3 -m retina_discovery.c3_bench | cmp - "$c/bench.json"
python3 scripts/c3_bench_review.py
~~~

All comparisons returned zero. The historical review printed PASS for D03 and D03-E1.
E2 used integer accumulation and rational products. E3 used sparse counts and Boolean combinations.
It matched E2 to 1.58×10⁻¹⁵ log₂, including exact context counts. A reverse check of E3 and the
E4 inclusion/complement check differed by at most 2.34×10⁻¹⁵. Regional review used rational
arithmetic and normalized coordinates. Bench review used integer minors and inclusion–exclusion.
Reviewers knew the reported outputs. No separate laboratory, blinded adjudication or external custody.

## Browser regressions and retained failures

~~~sh
python3 -m pip install --target ../browserlib playwright==1.62.0
PYTHONPATH=../browserlib python3 -B tests/matrix/browser.py
PYTHONPATH=../browserlib python3 -B tests/consultation/browser.py
~~~

Chromium 156.0.8078.79, temporary loopback servers. Matrix PASS on mobile Canvas and desktop WebGL
using aggregates. Cycle 3 checks include 320, 390, 1280 and 1440 px. Consultation PASS hosted
and portable at 320 and 1280 px. No volunteer, usability or clinical inference.

- Initial consultation offline build and one unit test failed on the changed shared revision helper.
  The exporter now checks the same closed guide list against the layered, pinned inventories.
  No teaching asset or historical checksum changed. Tamper tests reject drift in both.
- After adding E4 the first browser locator counted 17 disclosures instead of 16 cohorts.
  It now checks the separate E4 result and exactly 16 cohort entries.
- Live access limits and study conflicts remain in [C3-A2](cycle3/AMBIENT.md#L26) and
  [the screen](cycle3/COHORTS.md#L37). No ambient correction, human outcomes, new animal data,
  external reserved evaluation or complete raw Matrix replay were verified.
