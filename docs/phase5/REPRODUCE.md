# Play Phase 5

Use `--quick` for verification of the English edition. Full replay uses a disposable copy of the original edition in the parent directory. It keeps the original cache names and discards regenerated files after verification. Historical logs may be in Portuguese.

Use root of a branch clone `phase5/validation-functional`. Analytical editing with panel, PDF and verifier is in `9a044b25d9b7fd6c95d223eb6651d98000fde3a5`. Closing documents and subsequent logs do not change the calculations. The [Integrity manifest](../../manifests/phase5/integrity.csv) allows you to check bytes in a copy without Git. For differences and ancestry tests, use a clone with history.

## Quick conference without downloading arrays

Python 3.12.14, assertions enabled. The two verifiers below only use the default library. The panel works locally without connection. Open it. **Phase 5**, choose objective and study and expand the inventory to filter the questions by state.

```sh
python3 scripts/phase4/verify.py
python3 scripts/phase5/verify.py
```

For the calculation tests, create a separate environment outside the clone. The general environment of previous editions uses another h5py version. In this edition we validate 3.15.1. For reading PDF tables, PDFtotext and PDFimages of Poppler (25.03.0 in execution) are required. The summary uses regular DejaVu Sans and bold /usr/share/fonts/truetype/dejavu. The [log](../../manifests/phase5/logs/rerun.txt) includes the installed environment.

```sh
python3 -m venv ../rp5-env
source ../rp5-env/bin/activate
python3 -m pip install --only-binary=:all: -r scripts/phase5/requirements.txt
python3 -m pip check
python3 -m unittest discover -s tests/phase4 -v
python3 -m unittest discover -s tests/phase5 -v
```

## Recalculate with public data

The [script](../../scripts/phase5/reproduce.sh) uses one OpenBLAS thread, hash seed 1 and Agg backend. Examine licenses from [catalog](SOURCES.csv) and reserve local space before the method of obtaining. About 2.7 GB of compressed or native numerical files, as well as the environment and temporary ones. The RDS alone occupies 1,480,039,867 Bytes. There is no download of FASTQ, full Dryad or data from RUSH2A participants. Do not include caches in Git. Documentary query only files are not needed to recalculate.

```sh
# Choose one command. The first downloads missing public inputs.
bash -x scripts/phase5/reproduce.sh --fetch
# Alternatively, reuse verified local caches.
bash -x scripts/phase5/reproduce.sh
python3 scripts/phase5/verify.py
git diff --exit-code --stat
```

Unoption mode requires IDUA, Lee, Li caches and metabolism. Previous RHO and PRPF31 routines can consult suppliers if a file is missing, including in this mode. For strictly offline use, limit yourself to quick conferencing or fill the caches before shutting down the network. The recovery mode may fail if the supplier changes the format, license or content. Use the exact edition identified by SHA-256. Keep differences in a new review with impact assessment. Clean re-execution used previously recovered data without repeating bulky downloads.

| Inputs and default directory, relative to root | Verification and products |
|---|---|
| RHO in `../rhocache` | [Previous Manifest](../../mathematical-patterns/proteins/) and [reference](../../mutation-atlas/uniprot.csv) P08100 v250. S1 Manian, McKee and Roushar. [Tables and figures](../../results/phase5/rho/) |
| IDUA in `../scratch/phase5/atlas` or IDUA_CACHE | [Seven H5AD](../../gene-expression/matrices.csv), tainted pilot and sparse reading per file. [Aggregates and Curated](../../results/phase5/idua/) |
| Lee and Li in `../scratch/phase5/glia` or GLIA_CACHE | [Inputs](../../manifests/phase5/glia_inputs.csv), [RPGR units](../../manifests/phase5/glia_rpgr_units.csv). Nine matrices, Lee spreadsheet and RDS Figshare v5. Reader XDR specific to this file, with prefix pilot and 1.000 cells |
| PRPF31 in `../scratch/rna` or RNA_CACHE, RP_CACHE_ROOT points to `../scratch` | Four pools GSE307923. The deduplicated contrasts RDH12 come from the previous edition. [Glia and organoids](../../results/phase5/glia/) |
| Energy in `../scratch/phase5/metab` or METAB_CACHE | [Sources](../../manifests/phase5/metab_sources.csv), [read coordinates](../../manifests/phase5/metab_readings.csv) and [Xue](../../manifests/phase5/metab_xue.csv). woeg.pdf, feng.zip and xue4.jpg. [Outputs](../../results/phase5/metabolism/) |
| Review of articles, supplements and terms | Curated, documented, without distribution of the entire content. [Eleven domains](../../results/phase5/clinical/matrix.csv), [IDUA variants](../../results/phase5/idua/variants.csv) and [function](../../results/phase5/rho/functions.csv). Numeric integration does not repeat critical reading of documents |

The absolute paths in the catalogue describe the environment of the query. The URL column identifies the source. The 168 source records are the concatenation by order of name of the four files `*_sources.csv` in [manifests/phase5](../../manifests/phase5/). There are 157 distinct URLs. Six queries of complementary abstracts in glia do not have local copy or hash. Do not count URLs or article versions as replications.

## Numerical decisions and controls

- [RHO](PROTOCOLS/RHO.md) use 10.000 resamples paired by position, PCG64 4701, and 2,000 with readjustment, seed 5105. The alternative reader gives published tables and rounded numbers with absolute tolerance of 5.1 × 10⁻¹⁰.
- [Metabolism](PROTOCOLS/METABOLISM.md) reuse 256 Phase 4 draws, PCG64 20261224. Feng reasons use 10.000 conditional re-samples, PCG64 52026. In graphical readings, the ±2 pixel range represents reading resolution.
- [IDUA](PROTOCOLS/IDUA.md) and [glia](PROTOCOLS/GLIA_RNA.md) They use deterministic sums and contrasts. Synthetic tests of limits, absent values and duplicities verify code behavior. They don't generate clinical evidence.
- The CSV and PNG generated were compared byte to byte in the fixed environment. Versions of sources libraries, Poppler and BLAS and file metadata can produce differences in other environments. Check the divergence before accepting a new edition. The hashes check does not update the manifest.

## Redo panel and PDF

```sh
python3 scripts/dashboard.py
python3 scripts/phase5/summary.py
python3 scripts/verify.py
python3 scripts/verify_phase2.py
python3 scripts/verify_phase3.py
python3 scripts/phase5/verify.py
git diff --exit-code --stat
```

Optional environment navigation with Playwright Python 1.62.0 and Chromium on PATH (156.0.8078.79 on this run), via `python3 scripts/test_dashboard.py`. The test works offline, prohibits network requests, runs eight routes and six filters, in addition to previous collections and controls. [Log of the final check](../../manifests/phase5/logs/presentation.txt).

The [scientific result](FINAL_REPORT.md) distinguishes which items have independent implementation confirmation, which have external experimental observations and which depend on release. The code and aggregates are sufficient to inspect the decisions. To repeat the calculations from the matrices, the public versions indicated are required.
