# How to check and reproduce the continuation of Phase 5

Use `--quick` for verification of the English edition. Full replay uses a disposable copy of the original edition in the parent directory. It keeps the original cache names and discards regenerated files after verification. Historical logs may be in Portuguese.

[Protocol of each axis](PROTOCOLS/) · [Code](../../../scripts/phase5_ext/) · [Tests](../../../tests/phase5_ext/) · [Outputs](../../../results/phase5_ext/) · [Exact environment](../../../manifests/phase5_ext/environment.txt) · [SHA-256](../../../manifests/phase5_ext/integrity.csv) · [Clean checkout](../../../manifests/phase5_ext/execution.txt)

Work at the root of a clean copy of this review. For documental review and panel, archive files are sufficient. Generators rewrite derivatives, so the executable first checks the hashes of the distribution. No mode updates the reference manifest. Asserting scripts require Python without optimization. Do not execute with `-O`.

## Verification without network and without external data

The first sequence uses only the Python 3.12 standard library. It checks the three editions, files, internal links of continuation and denominators. You don't re-estimate the results.

~~~sh
python3 scripts/phase4/verify.py
python3 scripts/phase5/verify.py
python3 scripts/phase5_ext/verify.py
~~~

For suites, install once the [pinned environment](../../../scripts/phase5/requirements.txt). Installation of dependencies requires access to packages or a local mirror. Use Python 3.12 on Linux. The rapid routine performs 33 Phase 4, 24 tests of the first edition of Phase 5, 33 of the extension and numerical review using the versioned derivatives.

~~~sh
python3 -m venv ../rp5-env
../rp5-env/bin/python -m pip install -r scripts/phase5/requirements.txt
bash scripts/phase5_ext/reproduce.sh --quick
~~~

## Full extension re-execution

Reserve 6 GiB of available memory and 2 GB free disk beyond the environment. On reference Linux there is Poppler with `pdftotext` and DejaVu fonts in `/usr/share/fonts/truetype/dejavu/`. The default caches are clone's sister folders. Use these paths for independent auditing and avoid redefining `RNA_EXT_CACHE` and `ENERGIA_CACHE`. The first option below only gets the missing public entries. The second requires the same cached files and operates without network. Choose an execution option.

~~~sh
bash scripts/phase5_ext/reproduce.sh --fetch
bash scripts/phase5_ext/reproduce.sh --cache
git diff --exit-code HEAD --stat
git status --porcelain
~~~

The [executable](../../../scripts/phase5_ext/reproduce.sh) limits numerical libraries to a single thread, uses the seeds of protocols and checks the files at the end. If the provider changes the version, stop the exact comparison, save the two hashes and review the change. A compressed file can have new hash even with identical members. Hirami's routine checks out the package and every PDF. The revision in the reference environment uses the original v1 package. Fonts, Poppler, different numerical versions or renderers can change bytes of graphics and PDF. Do not overwrite hashes to erase a difference.

| Origin and processing | Inputs fixed outside the clone | Auditable output and limit |
|---|---|---|
| Historical Atlas and RHO | [Manian and Roushar](../../../mathematical-patterns/proteins/sources.tsv), two CSVs in `../rhocache` | Base count, 480 main pairs and refits in five subsets. It does not remake ClinVar, gnomAD, PRPF31 or RDS RPGR. |
| [RHO](RHO.md) | `../scratch/rho`, Scott S2 XLSX and PDF thesis. [Inputs and versions](../../../manifests/phase5_ext/rho_clinical_sources.csv) | S2 compared to S2.2. [Transcribed colonies](../../../manifests/phase5_ext/rho_colonies.csv) of pages PDF 236–239 and checked by another agent. This visual step is not automatic OCR. 800 predictions and sensitivity analyses, keeping normalizations separate. |
| [Energy](ENERGY.md) | `../scratch/energy`, [four files](../../../manifests/phase5_ext/energy_sources.csv) calculation, 377,383 bytes. Calibration in Feng version. | Analytical extraction, column resample and confrontation with M0–M4. The second reading checks ratios and simple errors. |
| [RPE](LYSOSOMES.md) | `../scratch/liso`, [GEO](../../../manifests/phase5_ext/lysosome_sources.csv), TAR of 42,024,960 bytes | Eight compacted matrices, four pairs per region before the sensitivity analyses. Aggregated outputs. |
| [RNA](RNA.md) | `../scratch/rna_ext`, [entries](../../../manifests/phase5_ext/rna_sources.csv) four series, 879,616,156 bytes of numerical data | [Units](../../../manifests/phase5_ext/rna_units.csv), organoid counts, class or file, contrasts and sensitivities. You don't use individual data from RUSH2A. |
| [Recovery](CLINICAL.md) | `../scratch/rho/hirami.zip`, [five files](../../../manifests/phase5_ext/plans.csv). [PIONEER totals](../../../manifests/phase5_ext/pioneer.csv) Documentally extracted. | It checks plan excerpts and algebraic bounds. The critical reading of the publications remains documentary. |

The complete routine reopens originals in [independent calculation](../../../scripts/phase5_ext/reviewer.py) and performs the RHO adjustments. The [opinion](ASSESSMENT.md) describes the limits of this review. The download option does not automate bibliographic searches, visual reading, subscription access, ethical requests or restricted data transfer. The 267 records in [SOURCES.csv](SOURCES.csv) correspond to 236 distinct URLs and include the 168 previous records. A source can generate more than one record. Historical absolute paths identify the caches of the source execution. Some hashes document metadata or HTTP errors, and do not establish receipt of the missing supplement. The absence of explicit license does not grant permission to redistribute the matrix.

## Panel and summary

Open [Dashboard-phase5.html](../../../Dashboard-phase5.html) locally. The document incorporates the data of the explorer and the [previous panel](../../../Dashboard.html). The interface test is separated from the numerical environment. Use Chromium in PATH and Python with Playwright 1.62.0. The test blocks network and checks widths of 390 and 1,280 px. The PDF is generated with ReportLab in deterministic mode and the edition reference date.

~~~sh
python3 scripts/phase5_ext/test_dashboard.py
pdfinfo reports/Phase5-continuation.pdf
~~~

The [manifest](../../../manifests/phase5_ext/integrity.csv) covers the new panel, the PDF, continuation documents, tables, figures, scripts, tests and auxiliary manifests. It excludes itself and the execution record that identifies the verified commit. The historical verifiers remain intact. [Reproduction of the initial edition](../REPRODUCE.md) · [Phase 4](../../phase4/REPRODUCE.md).
