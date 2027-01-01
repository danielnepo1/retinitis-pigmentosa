# Cycle 6: verification

Who ran it: the same party that wrote the code, knowing the results. This is an internal check. An independent audit is pending (gate C6-9 stays BLOCKED on that point).

## Environment

- browser: headless Chromium through Playwright, for the Explorer only
- libc: glibc 2.39
- platform: Linux-6.18.44-fc-v5796-x86_64-with-glibc2.39
- python: CPython 3.12.3 (the reference environment names 3.12.14)
- settings: virtual environment and RETINA_HOME outside the repository; PYTHONDONTWRITEBYTECODE=1

## Commands and results

Revision checked: `working tree on top of d2c3817, committed as the commit that updates this file`. Each row is one command run from the repository root.

| Kind | Name | Exit | Last lines of the output | Reading |
|---|---|---|---|---|
| verify | retina_english | 0 | {"status": "PASS", "tables": 235, "rows": 164533} | PASS |
| verify | retina_lab | 0 | Historical Lab · PASS · A/B/C · identical hashes Current Lab · PASS · identical trajectories and reanalyses · distinct code IDs | PASS |
| verify | retina_matrix | 0 | }, { "key": "progression", "status": "PASS", "sha256": "0b0cf6a4f251bb8b7327db2fd8111d0296b31ba23e275d9010c721a2b3cf2a05" } ] } | PASS |
| verify | retina_origins | 1 | g Replay") File "/home/user/retinitis-pigmentosa/retina_matrix/validation.py", line 28, in check raise ValueError(reason) ValueError: Diverging Replay | PRE-EXISTING: fails on main in this environment as well (baseline of block 1) |
| verify | retina_discovery | 0 | conflicts": [], "follow_ups": 6, "history": 10, "scope": "aggregate only", "status": "PASS", "study": "D01", "topics": 40, "verdict": "REFUTED" } | PASS |
| verify | retina_cycle6 | 0 | inst origin/main", "detail": "", "status": "PASS" } ], "clinical_n": 0, "status": "PASS" } | PASS |
| suite | campaigns | 0 | ---------------------------------------------------------------------- Ran 37 tests in 10.910s OK | PASS |
| suite | consultation | 0 | ---------------------------------------------------------------------- Ran 9 tests in 0.597s OK | PASS |
| suite | cycle4 | 0 | ---------------------------------------------------------------------- Ran 26 tests in 2.083s OK | PASS |
| suite | cycle5 | 0 | ---------------------------------------------------------------------- Ran 419 tests in 69.319s OK (skipped=3) | PASS |
| suite | cycle6 | 0 | -------------------------------- Ran 238 tests in 15.852s OK | PASS |
| suite | discovery | 0 | ---------------------------------------------------------------------- Ran 76 tests in 1.444s OK | PASS |
| suite | english | 0 | ---------------------------------------------------------------------- Ran 9 tests in 1.605s OK | PASS |
| suite | lab | 0 | ---------------------------------------------------------------------- Ran 31 tests in 1.047s OK | PASS |
| suite | matrix | 0 | ---------------------------------------------------------------------- Ran 102 tests in 16.728s OK (skipped=6) | PASS |
| suite | observatory | 0 | ---------------------------------------------------------------------- Ran 27 tests in 0.368s OK | PASS |
| suite | origins | 1 | ---------------------------------------------------------------------- Ran 21 tests in 0.895s FAILED (errors=1) | PRE-EXISTING: one error, the same replay check as the verifier |
| suite | phase4 | 0 | ---------------------------------------------------------------------- Ran 33 tests in 0.475s OK | PASS |
| suite | phase5 | 0 | ---------------------------------------------------------------------- Ran 24 tests in 0.158s OK | PASS |
| suite | phase5_ext | 0 | ---------------------------------------------------------------------- Ran 33 tests in 0.092s OK | PASS |
| tool | retina_claims | 0 | MATCH counts_with_results stated=41 recomputed=41 data/counts.json 59 of 59 claims match | PASS |
| tool | verify_phase2 | 0 | OK · 26,169 PMIDs, 341 NCTs, 184 genes, 2,837 tests, external control, network, dashboard and links. | PASS |

Classes: PASS; PRE-EXISTING (fails on main as well, recorded at the baseline, not caused by this branch); REGRESSION (caused by this branch); ENVIRONMENT; MISSING INPUT. A skipped test is not a pass.

## Deterministic replay

`python -m retina_cycle6 run --profile offline-minimal` was run twice in a row. Both runs passed every step and reported no stored file changed (sha256 of every file under manifests/cycle6 and docs/cycle6 before and after). The same is checked, with every socket refused, by `tests/cycle6/test_product.py`.

## Explorer

Static checks (structure of the file, in `tests/cycle6/test_product.py`): one file, no external address in a resource, language and viewport declared, a tab list, the F1 panel labelled.

Navigation evidence (headless Chromium, real clicks and keys): mobile390: 10 views opened, 0 console errors, 0 requests outside the file, widest horizontal overflow 0 px, arrow and End keys move between views, a filter and a source panel opened, the four presets of the mixture bench each give an observed mean of 36, Restore returns the example: true; desktop: 10 views opened, 0 console errors, 0 requests outside the file, widest horizontal overflow 0 px, arrow and End keys move between views, a filter and a source panel opened, the four presets of the mixture bench each give an observed mean of 36, Restore returns the example: true

Not done: a screen reader, a physical phone, a visual review by a person.

## Tests T01 to T27

The map is by file. `python -m unittest discover -s tests/cycle6` runs all of them.

| Test | Requirement | Files under tests/cycle6 |
|---|---|---|
| T01 | changed files, diverging plan, wrong revision, missing hashes stop the dependent computation | test_custody.py; test_results.py |
| T02 | a reserved cohort or alias is refused before any content is read | test_custody.py; test_strategy.py |
| T03 | libraries, eyes, regions and cells never multiply the number of animals | test_audit.py; test_atlas.py |
| T04 | log2, CPM, zero, floor, missing values and rounding follow each contract | test_audit.py; test_panels.py |
| T05 | exact enumeration for the stated group sizes, ties and strata | test_exact.py |
| T06 | a contrast with threshold 0.10 is not called significant at 0.05 | test_panels.py; test_review.py |
| T07 | eight selections and four inversions computed from the input | test_audit.py |
| T08 | INFEASIBLE kept; illegitimate decomposition blocked; shared reference and outcome detected | test_audit.py; test_panels.py |
| T09 | the A/B/C decomposition closes numerically | test_panels.py |
| T10 | confounding of strain and genotype, incompatible ages, inversion when Opn1sw is removed | test_panels.py; test_audit.py |
| T11 | pure mixture, global suppression and vanishing markers give distinct failures and abstentions | test_models.py |
| T12 | the atlas refuses to promote RNA to protein, clinical response or reversibility | test_atlas.py; test_product.py |
| T13 | shared sources create no fictitious replication | test_strategy.py; test_atlas.py |
| T14 | figures and tables agree with the generated files | test_results.py; test_product.py |
| T15 | the offline mode works with the network refused | test_product.py |
| T16 | two runs reproduce the deterministic part; the historical inventory is intact | test_product.py; test_results.py |
| T17 | O01: no validated dysfunction signature without a linked functional measure | test_panels.py |
| T18 | O02: an isolated rise of Pde6c across strains never yields protective compensation | test_panels.py |
| T19 | O03: overlapping intervals keep the order unknown; cross-sections are not tracking | test_atlas.py |
| T20 | O04: 84, 36, -48 and 57.14 per cent in both examples | test_models.py; test_product.py |
| T21 | O05: residual function, lost follow-up or one gain give no window and no irreversible limit | test_atlas.py; test_product.py |
| T22 | O06: an incomplete matrix stays descriptive; absence is not zero | test_models.py |
| T23 | O07: same aggregate, different survival and response, different readings | test_models.py |
| T24 | O08: cell means give no within-cell correlation; a large atlas adds no processed observation | test_strategy.py |
| T25 | O09: duplicating a publication does not raise a hypothesis; ties stay visible | test_strategy.py |
| T26 | O10: numbers without origin, missing citations, F1 mixed with F2, originality claims; a draft is not a publication | test_novelty.py; test_product.py |
| T27 | integration: ten IDs once, deliverables exist, Explorer and final report agree, no real output holds demo values | test_product.py |

## Commands documented with their final arguments

```sh
export PYTHONDONTWRITEBYTECODE=1 RETINA_HOME="$(mktemp -d)" RETINA_C6_WORK="$(mktemp -d)"
python -m retina_cycle6 --help
python -m retina_cycle6 run --profile offline-minimal          # no network, no inputs
python -m retina_cycle6 run --products O03,O05                 # selection by product
python -m retina_cycle6 fetch <folder outside the repository>  # NETWORK: pinned public tables
python -m retina_cycle6 run --profile audit --inputs <folder>
python -m retina_cycle6 run --profile public --inputs <folder> --date 2027-01-01
python -m retina_cycle6 verify
python -m unittest discover -s tests/cycle6
```

A command that lacks its inputs answers `BLOCKED` with the argument that would unblock it, and exits with a non-zero code.
