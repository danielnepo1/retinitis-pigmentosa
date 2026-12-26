# Matrix v4 · Scientist Studies

**Computational research · Not for clinical use**

Matrix v4 tests research questions under measurement constraints. Researchers can write a protocol or ask the agent to propose a hypothesis. The bench produces **synthetic F1 evidence only**, with `clinical_n = 0`. Estimates apply to the registered assumptions, instruments, groups and time window. Recovering a signal built into the model tests the design and analysis method. The biological relationship still requires independent testing.

The [seven v3 reports](README.md) retain their own contract and version 3.0.0. **F2** denotes retrospective reanalysis. **F3** (prospective external evaluation) and **F4** (clinical evidence) remain blocked. The agent cannot promote evidence. Earlier findings and limitations stand, including negative RHO transfer in Scott/Manian, intervals spanning zero for YC-001 and Nmnat1, Chen’s final Dataset S02 marked `BLOCKED` and RUSH2A with `clinical_n: 0`. RNA does not establish metabolic flux. ATeam1.03 does not measure absolute ATP concentration. See [RHO](RHO.md), [energy](ENERGY.md), [tissue](TISSUE.md) and [progression](PROGRESSION.md).

## Four reproducible studies

Each study starts with four independent simulated batches, three animals per arm per batch, two technical readings per channel per time point and 1,500 resamples. The effect is the intervention minus the negative control, in arbitrary units (a.u.), with a nominal 95% confidence interval (CI). Positive control and sham are additional arms. Costs include losses and failures.

| F1 report | Primary hypothesis | Effect and CI in a.u. | Verdict |
|---|---|---|---|
| [RHO in bounded window](../../reports/scientist/rho-janela/report.md) | Increase above 0.06 at 3 τ | +0.17383 [0.15458, 0.19630] | `CORROBORATED_IN_SILICO` |
| [Cross-channel glial response](../../reports/scientist/glia-cruzada/report.md) | Increase above 0.08 at 2 τ | +0.02325 [0.00491, 0.04150] | `REFUTED` |
| [Energy after pulse](../../reports/scientist/energia-pulso/report.md) | Decrease greater than 0.06 at 3 τ | −0.01350 [−0.03730, 0.00613] | `INCONCLUSIVE` |
| [Structural integrity with drift](../../reports/scientist/estrutura-deriva/report.md) | Decrease greater than 0.06 at 4 τ | No unblinding | `BLOCKED_BY_DATA` |

**Why refute a positive difference?** In `glia-cruzada`, the simulator has no causal link between chaperone and glial marker. Even so, the sample CI was above zero. The positive control separated from vehicle, but even the upper bound for the test contrast fell below the registered minimum of 0.08 a.u. Sensitivity analyses also excluded this magnitude. The verdict concerns the prespecified minimum effect. This false positive for a nonzero effect illustrates the danger of changing the question after seeing the result.

In `energia-pulso`, three primary readings were missing. The range under extreme imputation crossed the threshold and the constant-effect prediction performed worse than zero on held-out batches. In `estrutura-deriva`, all four calibration checks failed. The blocked result and expenditure remain in the record.

## Execute a local investigation

From the repository root, the Scientist CLI needs only the Python 3.12 standard library. The server and general verification also require the [v3 dependencies](../../retina_matrix/requirements.txt). Use a private directory for each history. These examples use the same base directory as `serve --home`, defaulting to `RETINA_HOME` or `retina_campaigns/runtime/`.

~~~sh
export RETINA_HOME="$(mktemp -d)"
python3 -m retina_matrix scientist design pilot --seed 73 \
  --model energy --factor stress --time 2 --direction decrease \
  --intensity 0.5 --margin 0.06 > "$RETINA_HOME/plan.json"
python3 -m retina_matrix scientist preregister "$RETINA_HOME/plan.json" > "$RETINA_HOME/receipt.json"
python3 -m retina_matrix scientist run pilot > "$RETINA_HOME/blinded.json"
python3 -m retina_matrix scientist evaluate pilot
python3 -m retina_matrix scientist propose pilot > "$RETINA_HOME/next.json"
python3 -m retina_matrix scientist list
python3 -m retina_matrix scientist audit pilot
cat "$RETINA_HOME/scientist/pilot/report.md"
~~~

With just `design pilot --seed 73`, the agent uses deterministic random streams to choose a factor and channel and propose a direction. It can suggest cross-channel relationships. Literature novelty and biological plausibility require human review. Edit the JSON **before registration**. Check that the free text in `hypothesis` agrees with the worker test defined by `primary` and the statistical plan.

If the output of `propose` contains a non-null `protocol`, it can go directly to `preregister`. The next study receives new animals, an ID and a seed. The budget deducts the cost of the previous run. The researcher decides whether to proceed.

To view, start `python3 -m retina_matrix serve --port 3000` in the same environment and open [Scientist Studies](http://127.0.0.1:3000/#scientist). The server applies Matrix authentication. `GET /v4/studies` separates local studies from published ones, without exposing readings or the allocation key. The Web displays statistics calculated by the engine and exports the abstracts. The graph uses its own scale per study, with zero and margin marked. The interface does not register, unblind or modify runs. The free texts of local studies are visible to those who have access to the server. Do not include personal identifiers.

## Design a study from scratch

[ProtocolSpec](../../retina_matrix/scientist/protocol.py) accepts a dictionary or the corresponding JSON object via the CLI. See `protocol` in the archived [two-channel contract](../../manifests/matrix/studies/glia-cruzada/preregistration.json). The following example uses genotype as the sole contrast and a primary structural measurement.

~~~python
from pathlib import Path
import os
from retina_matrix.scientist import ProtocolSpec, preregister, run_study, evaluate_study

root = Path(os.environ["RETINA_HOME"]) / "scientist"
ref = dict(name="reference", role="negative", genotype="WT",
           chaperone=0, stress=0, glia=0, start=0, end=4)
spec = ProtocolSpec(dict(
    id="genotype", seed=802,
    hypothesis="The mutant structural index falls by more than 0.05 a.u. versus WT at 3 τ.",
    groups=[ref, ref | dict(name="mutant", role="treatment", genotype="mutant")],
    models=["progression", "rho"], times=[0, 1, 3],
    primary=dict(model="progression", time=3, direction="decrease", margin=0.05),
    batches=4, n_per_group=16, technical=2, bootstrap=2000,
    instrument=dict(missing=0.02, batch_sd=0.04),
    budget=dict(animals=100, credits=2800, minutes=1900),
))
print(preregister(root, spec)["sha256"])
run_study(root, "genotype")
print(evaluate_study(root, "genotype")["analysis"])
~~~

- Choose a subset without repetitions of `rho`, `energy`, `tissue` and `progression`. All measurements share the same individuals in up to 16 distinct and increasing moments from 0 to 4 τ. One channel and instant form the primary outcome. The positive margin in a.u. needs to reach resolution.
- Use one `negative` and a `treatment`. Add `positive` and `sham` where applicable. Each arm declares genotype, window and dimensionless intensities in [0, 1]. A sham is an explicit simulated condition. The configuration of its factors is up to the author.
- Register 3 to 20 batches and 6 to 200 animals **in total per arm**, a multiple of the batch count, with at least two animals per cell. Allow 1 to 10 technical readings per occasion, up to 50,000 readings per study and 500 to 5,000 resamples. The fixed-size protocol does not replace lost animals.
- The budget limits simulated animals, credits and operational minutes simultaneously. Each animal costs 5 credits and 2 minutes. The QC per batch and channel costs 4 and 3. Each RHO reading, energy, tissue or progression costs respectively 2/1, 3/2, 4/3 or 5/4 in credits/minutes. These are planning hypotheses without real quotation. Operational minutes do not convert τ into physiological time.

## How Separation Works

The [Scientist workflow](../../retina_matrix/scientist/workflow.py) sends the operational design to a [disposable process](../../retina_matrix/bench/__main__.py). The bench seed derives from the SHA-256 of the entire canonical protocol, including the ID and seed. Changing even the language changes the draw. Separate streams cover allocation, animals, batches, calibration, losses and readings. Randomization uses balanced blocks within batches. The process receives neither hypothesis text nor decision rule. Scientist receives opaque IDs, batch, channel, time, replicate, value, unit, status, QC and cost. Biological state exists only in the bench process.

After all QC checks pass, unblinding replays the run and verifies the SHA-256 hashes of readings, controls and cost. It returns only the ID-to-arm mapping. Primary analysis stores the mapping in `evaluation.json`. Failed QC maintains blinding. Subsequent sample-size or positive-control failures block interpretation after unblinding.

| Channel | Bench F1 Premise |
|---|---|
| `rho` | Trafficking transition from v1 with basal WT or mutant and chaperone response. No adjustment for specific variant. |
| `energy` | Relative index of model H01/M3 of v1, with high demand in the stress window. |
| `tissue` | Marker v1 in response to glial intervention. No regeneration or function inference. |
| `progression` | Synthetic exponential decay by genotype and stress. No patient data and no area scale. |

Channels can be measured together. A shared individual effect can induce correlation. The engine does not estimate causal coupling between channels. To add an adapter, declare its observable and cost in the [catalog](../../retina_matrix/bench/__init__.py), implement the response only in the bench process, describe external validation in [design.py](../../retina_matrix/scientist/design.py) and test domain, units and blinding. Register a new code version separately and preserve previous study histories.

### Instrumental imperfections

The contract expands the defaults of `instrument`. Gaussian animal and batch deviations are shared within their respective units. Technical noise has standard deviation `noise × (1 + |signal|)` in a.u. The model includes drift in a.u./τ, finite resolution, a detection limit and saturation. Two standards at 25% and 75% of the usable range are measured at the beginning and end. The error tolerance is the larger of one step and 5% of the range. Calibration failure shifts the signal by 30% of that range.

`missing` removes random readings. `systematic_loss` removes whole animals from treatment. The stored codes `ausente` (missing), `abaixo_ld` (below detection) and `saturado` (saturated) have null JSON values for distinct reasons. A quantized zero has status `zero` and value 0. In-range values have status `ok`. Censoring is handled on the clipped instrument scale. Signal above the ceiling remains unknown.

## Decision and next test

The [analysis](../../retina_matrix/scientist/analysis.py) averages valid readings per animal, then animals per arm within batch, then contrasts with equal weight per batch. It resamples batches and then animals within each arm of each selected batch. The CI uses the 2.5th and 97.5th percentiles. Coverage can be poor with few batches. Technical replicates, times and channels do not increase the animal count.

The baseline predicts zero contrast. The competing model predicts the mean contrast in the remaining batches. Both use leave-one-batch-out mean absolute error. Three sensitivity ranges assess batch omission, local propagation of doubled technical noise with quantization, and imputation at instrument extremes. Use zero and the ceiling for missing readings, zero and the detection limit for readings below it, and the ceiling for saturation. These separate scenarios have no joint coverage guarantee.

1. Failed QC, fewer than two evaluable animals per arm per batch or failure of the positive control to separate robustly from the negative control in either direction blocks interpretation.
2. Orient contrasts in the predicted direction. If the entire CI and all three sensitivity ranges fall below the margin, refute the registered magnitude.
3. F1 corroboration requires all ranges and the CI above the margin, lower error than the null and, when present, robust separation from sham in the predicted direction. Otherwise the verdict is inconclusive.

The [selector](../../retina_matrix/scientist/design.py) compares three equally likely predictions for new batches — zero, the constant signed margin and the observed contrast scaled by relative intensity or time. It considers fractions of ¼, ½, ¾ and 1, seven batch counts and one, two or four technical readings. It retains controls, selects the largest feasible balanced sample for each design and uses only the primary channel. Approximate uncertainty combines observed between-batch dispersion, individual variation, noise and resolution. Mutual information in bits uses a normal approximation partitioned at the midpoints between predictions. The score accounts for binomial retention and the configured calibration failure probability. It does not model all censoring, drift or dependence between failures. The maximum applies only to this grid and these assumptions. Ties favor fewer credits.

The proposal stores forecasts in `rivals`. If registered, the next analysis scores all three on new batches without changing the decision criterion retrospectively. A blocked study or insufficient balance yields `protocol: null`. Budgets apply to a protocol and its successors. No global budget spans directories.

## External audit

1. Obtain a trusted revision and run `python3 -m retina_matrix verify`. The inventory includes code, interface, contracts, raw F1 data and reports. To repeat all seven v3 calculations, use [strict mode with authorized sources](README.md#reproduce-all-seven-reports). For historical commands run `python3 -m retina_english restore ../original` and use the restored tree.
2. Preserve original receipt outside the work directory **before collection**. The SHA-256 of each event covers the object without the external field `sha256`, in JSON UTF-8 with ordered keys, no extra spaces and no NaN. `previous` links preregistration, run, evaluation and proposal. The hash of the file in the inventory covers the full bytes and therefore is different from the hash of the event.
3. Inspect `preregistration.json`, then `run.json` and the QC standards. When `evaluation.json` releases allocation, recount animals by arm and batch. Compare the CI, controls, losses, sensitivity analyses, score and balance with `report.md` and `proposal.json`. Register a new scale and margin for the proposed real assay and review its refutation criterion.
4. Repeat in identical environment. The edition uses CPython 3.12.14, Linux x86-64 and glibc 2.41. `audit` recreates the entire study in empty directory and compares all byte to byte files, including exploratory analyses. The command does not modify the originals.

~~~sh
python3 -m retina_matrix scientist list --published
python3 -m retina_matrix scientist audit glia-cruzada --published \
  --expected 6f659c0d31401732c83c015371960d21a961e739a4042c82b8623fe7e596442e
for id in rho-janela energia-pulso estrutura-deriva; do
  python3 -m retina_matrix scientist audit "$id" --published
done
~~~

**Exploratory analyses.** After evaluating `pilot`, this amendment uses the same observations at baseline. The engine seals the amendment against the original evaluation before recalculation. Output and report in `explore-<hash>/` are automatically labeled exploratory. The primary analysis and proposal remain intact. New designs or data collection require another ID.

~~~sh
cat > "$RETINA_HOME/baseline.json" <<'JSON'
{
  "hypothesis": "At baseline the energy index already differs by more than 0.06 a.u.",
  "primary": {"model": "energy", "time": 0, "direction": "decrease", "margin": 0.06}
}
JSON
python3 -m retina_matrix scientist evaluate pilot --explore "$RETINA_HOME/baseline.json"
python3 -m retina_matrix scientist audit pilot
~~~

**Limits of custody.** Process and interface separation cannot prevent the machine owner from reproducing the mechanism using code and seed. A local SHA-256 cannot establish authorship, date, blinding against an administrator or completeness of the study record. Exclusive writes prevent replacement through the API. Replay detects discrepancies. To protect against rewriting or deleting the entire history, entrust copies and hashes to an independent custodian. External data validation follows [separate v3 custody](VALIDATION.md).
