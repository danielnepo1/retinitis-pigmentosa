# Stage 4 reproduction

Use `--quick` for verification of the English edition. Full replay uses a disposable copy of the original edition in the parent directory. It keeps the original cache names and discards regenerated files after verification. Historical logs may be in Portuguese.

At the root of a clean copy of the branch, use Python 3.12.14 with enabled assertions and poppler pdftotext (25.03.0 on run). The [requirements](../../scripts/phase4/requirements.txt) set the environment of the new calculation. For old PDF and dashboard generators, see [Phase 3 validation](../../validation/phase3.md). No need to download clinical data.

## Offline Conference

With libraries installed, these commands confer the published edition without consulting the suppliers. Isolated integrity check only uses the default library.

```sh
python3 scripts/phase4/verify.py
python3 scripts/phase4/audit_base.py
python3 -m unittest discover -s tests/phase4 -v
```

## Analytical re-implementation

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --only-binary=:all: -r scripts/phase4/requirements.txt
bash -x scripts/phase4/reproduce.sh
git diff --exit-code
```

The [executable](../../scripts/phase4/reproduce.sh) shows each command and stops in the first error. First check the frozen edition. He wrote tables and figures of Phase 4 and compared SHA-256 at the end. To rotate an axis, use the same commands as your section in the executable. The draft access and literature extraction are manual curation. Computer execution does not re-trace human screening or validate rights or clinical results.

* RHO reuses `../rhocache`, including P08100.json. The historical program checks the nine entries of [sources.tsv](../../mathematical-patterns/proteins/sources.tsv). When the cache is empty, the generators consult the public sources. The local observed consumption of RHO was about 10 MB. A different version of the reference stops the execution.
* RNA uses `RNA_CACHE` (default `../scratch/rna`) and `RP_CACHE_ROOT` (upper RNA cache paste) to reuse redescache and phase2cache/geo. Pilot of a matrix before four, total of public RNA inputs of the order of 150 MB. The expected files are in [rna_sha256.csv](../../manifests/phase4/rna_sha256.csv). Changes in dynamic metadata can block new collection. Get the frozen version back, without swapping hashes to pass a test. Never put the caches on Git.
* Clean execution in separate worktree reused only checked input caches. New virtual environment, a thread OpenBLAS, PYTHONHASHSEED=1, Matplotlib Agg. No paid services were required. [Installation](../../manifests/phase4/logs/pip.txt) · [Execution output](../../manifests/phase4/logs/clean.txt) · [Full Executor](../../manifests/phase4/logs/integrated.txt).
* [Integrity](../../manifests/phase4/integrity.csv) covers scripts, protocols, tests, demonstrations and results. Comparing this edition requires byte identity. The second implementation by SVD accepts absolute difference up to 10−8 in rounded results. The comparison RNA with the historical table of five decimal places allows 5.01 × 10⁻⁶. Platforms, linear algebra libraries and distinct graphical sources can produce byte differences. Register and review such differences before completing playback. Do not automatically recalculate or replace the manifest.
* To compare two copies of RNA results, there is the option `python3 scripts/phase4/rna_report.py --compare-root COPY_PATH`. It's an additional check on the complete outputs. A [recorded comparison](../../results/phase4/rna/reproducibility.csv) covers 28 products.

## Traceability

The 30 commands of [historical reproduction](../../manifests/phase4/logs/base.txt) occurred in 23294062f00d866585d77c7fdd13ec27471844ac. The log stores output code and last lines. The PDF generators were only executed in this worktree. The first calculation of RHO is in c862c89, after protocol 5df88c4. The extension was specified in 6836426 and implemented in 8b3776. The revision e0b0fa1dc5cd5be12c2ac491b738a828ec0d4e21 contains the four-axis calculations, including the synthetic contract. The revision be0c53d7841e557f29ea60c561fe3edf88563350 includes the executioner, verification, computer audit and the clinical matrix of eight studies. The first RNA, metabolism, and RUSH2A protocols are in 581dac3. Each amendment is identified in the document or additional file.

The [source catalog](SOURCES.csv) gives authorship, version, access, location, transformation and use. Records include versions of the same source. External or cache paths identify the file analyzed on the source computer, without warranty of permanence. The hashes of the documentary extractions refer to the specified file, which may be a synthesis of metadata, rather than to the content of the publication. Data entries for each fit are in the axis manifests and inventory are in [base.json](../../manifests/phase4/base.json). The seeds of RHO were 4701 and 4711, the synthetic contract was 4702 and the scenarios were 20261224. There is no raffle in the RNA analysis.
