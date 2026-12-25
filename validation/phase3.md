# Stage 3 reproduction

The edition uses Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Run from the repository root with enabled assertions. The h5py dependency of the project is also in [requirements.txt](../scripts/requirements.txt). The check commands below only use the published tables.

```sh
python3 scripts/verify.py
python3 scripts/verify_phase2.py
python3 scripts/verify_phase3.py
python3 simulations/verify.py
python3 mathematical-patterns/proteins/verify.py
python3 mathematical-patterns/networks/verify.py
```

The first block reconciles the original collection, the intersections and the panel. The Phase Checker 3 Checks 96 symbols, covers and classes, 2,700 variants, identifiers, transcripts, replacement direction, CpG including on the edges, six types of pairing, average statistics, multiple test adjustment and overlap with the assay of the RHO. The specialized verifiers check the equations, exits of Monte Carlo, structure data, networks and controls.

## Recalculate without further consultations

In a clean working copy, the following commands remake the simulations and main sequence tests. The last line allows checking whether the tables and the panel remained identical. Small numerical differences are possible between platforms.

```sh
python3 simulations/model.py
python3 simulations/anchors.py
python3 simulations/compare.py
python3 simulations/prioritize.py
python3 mathematical-patterns/dna/test.py
python3 scripts/dashboard.py
git diff --exit-code -- simulacoes padroes-matematicos Dashboard.html
```

A [statistical specification](../mathematical-patterns/protocol.md) was recorded before the contrasts in the commit `e45d9fc`After the case count. The expanded phase analysis, the 500 new pairings, the division of trafficking by position and the comparison of membrane orientations are exploratory. No test turns research priority into probability of cure.

## Recalculate from public sources

1. Run the steps of [Atlas](../mutation-atlas/README.md), including genomic context verification. Use the files with the registered versions and sums. Some addresses of the databases provide only the latest version.
2. Redo [Sequence tests](../mathematical-patterns/README.md), analyses of the [rhodopsin](../mathematical-patterns/proteins/README.md) and [nets and organoids](../mathematical-patterns/networks/README.md). For simulations, the [method](../simulations/METHOD.md) explains how to re-extract the supplement data. The cache folders are repository sisters and are not published.
3. After obtaining the rhodopsin tables and UniProt cache, turn `python3 findings/cross_reference.py` and `python3 findings/topology.py`. Rebuild the panel and run the checks again. The transcribed input tables and priority notes are documented editorial decisions without automatic updating.
4. To check the presentation, use `python3 scripts/test_dashboard.py` and `python3 scripts/report.py --fase3` with Playwright, Chromium and pypdf. The browser test works offline at widths of 375 and 1,280 pixels. The print gives four pages, links, text and space before the footers. PDF can vary with the sources and metadata of generation.

No identifiable clinical data are required. Bulk primary data and personal data should remain out of public history. Computer playback checks the numbers of this issue. Biological validity requires independent studies.
