# Retina Lab · Matrix 3.0

**How far does a reconstruction miss a withheld measurement?** The first experiment uses real optical coherence tomography (OCT) images. The bench also compares predictions with published experiments on rhodopsin, metabolism, electrophysiology and tissue. USH2A progression remains synthetic.

[Results and decisions](REPORT.md) · [Source catalog](CATALOG.md) · [Audit](AUDIT.md) · [Code](../../retina_matrix/) · [Tests](../../tests/matrix/) · [Release manifest](../../manifests/matrix/release.json)

[Scientist Studies · Matrix v4](SCIENTIST_V4.md) adds a synthetic benchmark F1, with preregistration, blind instruments and replay audit.

## Getting started

At the root of this revision, on Linux with CPython 3.12, create a private environment. The option of campaigns with isolated equations retains the safety requirements of the [v2](../campaigns/README.md).

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r retina_matrix/requirements.txt
python -m retina_matrix verify
python -m retina_matrix serve --port 3000
~~~

Open [Matrix locally](http://127.0.0.1:3000/). The bench uses local v2 graphics assets. All seven reports can be read and four recalculated without additional files. Under `skipped`, the console lists the three recalculations that still need original data. The OCT example averages 12 volumes of 19 slices without foveal alignment. Main results cover all 20 volumes.

The server starts the campaign worker with the same history as v2. For a disposable installation, point `--home` to an empty private directory. Use one worker per directory. Visit [/v2](http://127.0.0.1:3000/v2) for Campaigns or [/v1](http://127.0.0.1:3000/v1) for the original bench. Legacy fragment links route to v2.

## Reproduce all seven reports

The [OCT guide](OCT.md) identifies the annotation ZIP and corresponding tree of 530 TIFFs. The [ERG guide](ERG.md) identifies the original file. Keep these sources in a private directory outside Git and outside the results directory. The server enables individual volumes only when the collection is configured. Enable this only where all operators have permission.

~~~bash
export OCT5K_ZIP=/data/private/OCT5k.zip
export RASTI_ROOT=/data/private/originals
export ERG_FILE=/data/private/PRAC1.TXT
sources=(--oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE")
python -m retina_matrix verify --require-all "${sources[@]}"
python -m unittest discover -s tests/matrix -v
python -m retina_matrix serve --port 3000 "${sources[@]}"
~~~

The reference installation uses CPython 3.12.14 on Linux x86-64, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. Verification compares the SHA-256 of the recalculated canonical JSON to that of the edition. A divergence requires investigating sources, code and numerical environment. Don't replace the manifest to get a result through. The identity of the manifest depends on a trusted copy of the revision. Energy and tissue analyses are based on aggregates. The routines to repeat the extraction from PDFs and the TAR are listed in the specific guides.

## Inspect reconstruction

1. In **Anatomy**, select a sample, a source of support contours and an interpolation method. Odd-numbered slices provide support. Evaluation uses internal even-numbered slices withheld from input. Controls display one-based numbering.
2. Drag or use arrow keys in the mesh. Use + and − to zoom in or out, Home to restore. The legend isolates every border. The clear line indicates the slice under analysis. Visual separation extends the distance between surfaces without changing calculations. The 3D depth only expresses order.
3. Compare the observation with the forecast and the thickness error. Point a column or use arrows on one of the three frames. The difference between readers measures the dispersion of the tracings. A narrow red mark in the observation identifies column without consensus, if any. The expandable table allows you to jump directly to slices of interest.
4. **Error Map** shows the absolute error of thickness in withheld slices. The color is shared by the surfaces. The anchors get dark. The numerical result is calculated in the columns of each slice before graphical downsampling. The mesh softens the transition between samples. The browser offers a projection in Canvas when missing WebGL 2.
5. **Hide Reference** facilitates visual inspection. The browser already has access to the retrospective reference. Blind confirmation requires [Separate evaluator](VALIDATION.md).
6. **Recalculate** repeats the full report of the selected origin. **Export JSON** downloads the aggregate report from the edition. The page **Validation** lists each hash and the state of the recalculation in this session. Visualization controls do not change the scientific protocol.

## Commands and controls

| Purpose | Command or guide |
|---|---|
| Consult a report and recalculate the same study | `python -m retina_matrix report rho` and `python -m retina_matrix run rho` |
| Identify assays and entries | [Catalog](CATALOG.md) with keys `oct`, `oct_auto`, `rho`, `energy`, `erg`, `tissue` and `progression` |
| Generate table by volume in private environment | `python -m retina_matrix.volumes "$OCT5K_ZIP" --originals "$RASTI_ROOT"` |
| Evaluate future authorised series of ATeam1.03 | `python -m retina_matrix energy-series file.csv` according to [contract](ENERGY.md) |
| Planning independent units from a pilot | [Sample size simulation](SAMPLE_SIZE.md) |
| Fix outcomes, predict, evaluate once and review | [Custody and review](VALIDATION.md) |
| Test interface on disposable servers | `python tests/matrix/browser.py` with Python and Chromium Playwright installed separately |

The interface test uses the three environment variables when present. The standard set of software tests omits raw data tests that are not configured. For a complete reproduction check out the strict mode, absence of omissions in the tests and Git revision.

## Continuous operation

Matrix v3 retains bounded jobs, history, proposal review and resumption from the [v2 worker](../campaigns/README.md). It runs one reference recalculation at a time on demand. Recalculations do not feed the autonomous search and end when the web process closes. The agent cannot promote a model itself or query private outcomes through the server.

In an authorized facility, see [v2 Linux guide](../campaigns/SERVER.md). To use Matrix with the aggregates, install v3 dependencies in the virtual environment of the installation. Apply [service override](../../deploy/matrix/matrix.conf) in `/etc/systemd/system/retina-web.service.d/matrix.conf` before activating the web service. It keeps the folder shared with the worker and requires `RETINA_AUTH` from the original unit. The installation in environment created with `--without-pip` can use `python3.12 -m pip --python .venv install -r retina_matrix/requirements.txt` from a Python with pip compatible.

Check out the units with `systemd-analyze verify`, reload the configuration and check the authentication and pulse of the worker before releasing access. The example listens in loopback and depends on TLS and the access controls of the target server. Option `--private-preview` presupposes an external layer that already authenticates the owner. Do not use it for open publication. The scientific review uses distinct Unix accounts and an database external to the service. Server mode does not provide access to clinical data.
