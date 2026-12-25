# Reproducing edition 1 · December 25, 2026

The original campaign used base `6b3f94ef48d62f6d7746a49dea36121e54333ad5`. The [inventory](../../manifests/origins/inputs.json) records versions, URLs, transformations, rights and hashes for eight verified external originals and local derivatives. See [bibliographic sources](../../manifests/origins/sources.csv) and [audit](AUDIT.md). Hashes confirm byte identity against a trusted edition. They cannot establish priority against an administrator who controls the record.

## Reproduce without retrieving external data

Run from the project root. The reference environment uses CPython 3.12.14 on Linux x86-64 with glibc 2.41. Install Matrix dependencies and the additional phase and Lab requirements for the six historical suites. The v4 bench uses the standard library. No clinical data are needed.

~~~sh
python3 -m venv ../origins-env
. ../origins-env/bin/activate
python3 -m pip install --only-binary=:all: -r retina_matrix/requirements.txt -r scripts/phase5/requirements.txt -r retina_lab/requirements.txt
export OPENBLAS_NUM_THREADS=1
python3 -m retina_origins verify
python3 -m retina_origins registry > ../registry-origins.json
python3 -m retina_origins panel > ../origins-dashboard.json
python3 -m retina_origins run | cmp - manifests/origins/results.json
python3 -m unittest discover -s tests/origins -v
python3 -m retina_lab verify
python3 -m retina_matrix verify
~~~

`registry` converts four Markdown tables into JSON with questions, edges, hypotheses, methods, results, negative findings and gaps. PMIDs identify sources. `panel` produces the dashboard view. `run` checks inputs and runs F2 before F1, including registration in a temporary directory, a bench in a separate process, QC, unblinding, decision, proposal and byte-for-byte replay. The v4 bench preserves blinding if QC fails. The catalog remains unchanged. `verify` additionally checks the Matrix inventory, dashboard and numerical output. Never update hashes to bypass a discrepancy.

The [JSON results](../../manifests/origins/results.json) cap serialization at ten decimal places to control floating-point noise. This does not imply instrumental precision. SHA-256 identifies the code. The manifest identifies the Git base, the [protocols](PROTOCOLS.md) specify the resampling seed, and the [contract](../../manifests/origins/control.json) specifies the bench seed. P1 reports MAE gains in ratios to WT. P2 compares PRCD/α-tubulin. P3 indexes age in weeks and reports µV and µm. P4 reports pmol/µg at each indicated sampling time in seconds, without dividing by time. P5 preserves ONL percentages, SEM and denominators in the [CSV](../../manifests/origins/peaks.csv) and gives differences in percentage points. F1 uses arbitrary units with no participants. The P5 rounding scenario and P3 Bonferroni intervals were added during review.

Use `design.trajectory` to inspect the reduced model. Sensitivities describe how dysfunction changes with direct and mediated gains. The configuration fixes exogenous inputs by profile and time. The Matrix bench is a separate control.

~~~sh
python3 - <<'PY'
from retina_origins import DATA, design
import json
spec = json.loads((DATA / 'design.json').read_bytes())
for row in design.trajectory(spec, "G1", 0, .5, clamp=True):
    print(row)
PY
~~~

To preserve the five artifacts of the original F1 control, run the following in an empty private directory using the verified historical snapshot. Its study ID, protocol, code and expected hash belong to that edition. The subshell keeps the active edition separate.

~~~sh
( export RETINA_HOME="$(mktemp -d)" && export SOURCE_DIR="$(mktemp -d)" && python3 -c 'from retina_english import extract; import os; extract(os.environ["SOURCE_DIR"])' && cd "$SOURCE_DIR" || exit 1
python3 -E -s -m retina_matrix scientist preregister manifests/origins/controle.json || exit 1
python3 -E -s -m retina_matrix scientist run origens-controle > "$RETINA_HOME/blinded.json" || exit 1
python3 -E -s -m retina_matrix scientist evaluate origens-controle || exit 1
python3 -E -s -m retina_matrix scientist audit origens-controle --expected 976cd098a8acb46fefe1ae90722964de93d757e6d96c9f008e898e645a38e30a && echo "Artifacts in $RETINA_HOME" )
~~~

To view the research summaries, run `python3 -m retina_matrix serve --host 127.0.0.1 --port 3000` and open [#origins](http://127.0.0.1:3000/#origins). Matrix applies its authorization checks and verifies the data before serving `GET /v4/origins`. This endpoint exposes no individual identifiers or external data files.

## Optional primary data audit

This optional check requires network access. Keep source files outside the repository. Use the pinned public URLs without credentials or purchases. The two XLSX files suffice to reproduce [measurements.json](../../manifests/origins/measurements.json). Only this optional extraction requires openpyxl 3.1.5.

~~~sh
python3 -m pip install openpyxl==3.1.5
export ORIGINS_CACHE="$(mktemp -d)"
python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import json, os
sources = json.loads(Path("manifests/origins/inputs.json").read_bytes())["sources"]
for name in ("caruso.xlsx", "megaw.xlsx"):
    meta = sources[name]
    with urlopen(meta["url"], timeout=90) as response:
        blob = response.read()
    if sha256(blob).hexdigest() != meta["sha256"]:
        raise ValueError(name)
    (Path(os.environ["ORIGINS_CACHE"]) / name).write_bytes(blob)
PY
python3 -m retina_origins.extract "$ORIGINS_CACHE" | cmp - manifests/origins/measurements.json
~~~

- **Scott and Manian.** In XLSX v1, compare D–H for the missense rows specified by `line` in [rho_s2.csv](../../manifests/phase5_ext/rho_s2.csv). Join Manian’s file by `protein` and check `composite_score` to nine decimal places against T in [pairs.csv](../../results/phase5_ext/rho/pairs.csv). Only the targeted panel provides the new outcome. Colony readings, the thesis and historical derivatives support the transfer audit. See [rights history](../../manifests/phase5_ext/rho_clinical_sources.csv) and [surface expression](../../manifests/phase5/rho_idua_sources.csv).
- **Megaw.** The Fig. 3 sheet gives the published ratio in column D. B/C calculated from printed intensities differs from this ratio by up to 0.000000197. The extractor verifies the reverse calculation B/D against C at the precision of column C, 0.01. It preserves D. See [structural evidence](STRUCTURE.md) for other checks and sample size limitations.
- **Caruso.** On the Figure 1 sheet use rows 5–7 and 21–23, columns S–Z and AC–AJ, excluding empty cells. Compute ONL means from columns with 12 distances excluding the optic nerve, in blocks starting at rows 5, 23 and 41. For Figure 4 use rows 20–22 and 34–36, mean and STDV pairs in columns B–I. In [measurements.json](../../manifests/origins/measurements.json), control precedes the ablation group. WT is the PRCD reference.
- **Arango-Gonzalez.** Verify the TIFF S2 hash. Read TUNEL, cGMP and Calpain rows in the Mutants half, using only mean, SEM and n per model. Exclude the TUNEL-normalized ratios. An independent visual inspection checked the transcription. Replay uses the verified CSV without OCR. See [interpretation and discrepancies](CONES_TRANSITION.md).

The new datasets adapt selected table entries from Megaw et al., Caruso et al. and Arango-Gonzalez et al. through label translation and aggregation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original authors’ attribution and terms remain in force. No third-party text or figures were republished. The project licenses and [NOTICE](../../NOTICE) remain unchanged.
