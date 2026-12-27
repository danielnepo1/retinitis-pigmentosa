# Retina Lab Engine v1.0

Retina Lab supports local computational research on retinitis pigmentosa. **Analysis** reprocesses versioned public data derivatives. **Experiments** generates paired synthetic scenarios to examine assumptions. Protocols, results and the bench maintain this distinction. No scenario demonstrates visual recovery or indicates treatment.

[Report and priorities](REPORT.md) · [Base](BASE.md) · [Independent audit](AUDIT.md) · [Numeric reference](../../results/lab/reference.json)

## Getting started

Start from the repository root on Linux with Python 3.12. The core and interface work offline without an AI service, additional installations or JavaScript compilation. The single-user server has no built-in authentication. Keep it on localhost or behind authenticated private access.

~~~sh
python -m retina_lab verify
python -m retina_lab serve
~~~

Open **http://127.0.0.1:3000**. In **Bench**, choose A and review the evidence. Select **Configure simulation**, keep seed 42 and run. Edit the configuration and change the increment from 0.35 to 0. Compare the contrasts. The trafficking shift disappears without shifting the signal. See Scott’s motivating data in **Analysis**. Illustrations are conceptual drawings and contain no microscopy or participant data.

In **Projects**, review H01–H10, competing hypotheses, blockers and priorities. In **Notebook**, filter 70 records and examine protocols, the atlas and local history. Inspect time dispersion, controls, event logs and provenance for each run. Replay recomputes the hash. Export a ZIP file for reproduction.

## CLI

~~~sh
python -m retina_lab catalog
python -m retina_lab index
python -m retina_lab plan
python -m retina_lab reanalyze A
python -m retina_lab reanalyze B
python -m retina_lab reanalyze C
python -m retina_lab run protocols/lab/A.json
python -m retina_lab run B --mechanism M2 --strength 0.5 --seed 17 --replicas 16
python -m retina_lab run C --until 2
python -m retina_lab history
~~~

Copy the 64-character identifiers of the output, replacing ID, ID1 and ID2. Compare only complete executions of the same family in the same environment.

~~~sh
python -m retina_lab resume ID
python -m retina_lab replay ID
python -m retina_lab compare ID1 ID2
python -m retina_lab export ID package.zip
~~~

For a new protocol, copy [A](../../protocols/lab/A.json), [B](../../protocols/lab/B.json) or [C](../../protocols/lab/C.json) out of the frozen directory. Use JSON or optionally YAML with PyYAML 6.0.3 installed in virtual environment by `python -m pip install -r retina_lab/requirements.txt`. The file needs to be valid before CLI options. Editable fields in this edition:

| Field | Values admitted |
|---|---|
| seed | Integer from 0 to 2147483647 |
| resource_budget.replicas | 2 to 32 |
| intervention_or_parameter_change.strength | 0 to 0.5 in A and C. 0 to 1 in B |
| mechanism | M0 to M4 in B |
| observation_schedule | Strictly increasing integers from 0 to 4, including both endpoints |

Each of the three questions has its own model, units, controls and analysis plan. A new question requires implementing, versioning and testing its contract. The lab does not fit new models on the test set. Known public data support retrospective reproduction. Keep held-out data out of this environment. Future validation with unseen outcomes requires a separate evaluator and segregated storage.

## Architecture, identity and resumption

1. [Evidence](../../retina_lab/evidence/registry.py) connects adapters to hashes [frozen](../../manifests/lab/inputs.json). Inherited archives preserve the provenance of [continuity](../phase5/continuation/SOURCES.csv). The application does not download matrices. Previous HTML panels remain available without modification.
2. [Biology](../../retina_lab/biology/state.py) initializes a virtual unit per replicate and paired copies between conditions. Each scenario has explicit transitions. Unknown quantities are absent. See [model descriptions](REPORT.md).
3. [Design](../../retina_lab/core/experiment.py) accepts exclusively verified combinations, with compatible units, budget and instruments. The engine freezes a copy of the plan before the first step.
4. [Instruments](../../retina_lab/equipment/registry.py) only observe the contracted channel. The [readers](../../retina_lab/equipment/archive.py) check the original derivative files. There are no biologically calibrated instruments in this issue.
5. The [scheduler](../../retina_lab/core/scheduler.py) uses a serial queue, a local lock and atomic replacement at each step. Time, instrument and unit follow a fixed order. Baseline precedes intervention. Each virtual batch takes one turn, and each step ends before the next. The local server processes one simulation at a time without waiting for biological time to pass. The budget limits readings and replicates. It does not reserve RAM or schedule distributed work.
6. [Analysis](../../retina_lab/analysis/validation.py) uses only observations and compares paired scenarios. The three re-analysis adapters maintain historical designs. The [planner](../../retina_lab/analysis/planner.py) directs explicit priorities.
7. [Bench](../../retina_lab/dashboard/) consumes the local API. The API only receives protocols or identifiers. There is no editing route for values, weights, readings or decisions.

Identity includes the base, Python files, environment, input hashes and complete protocol with version, initial status, changes, solver and seed. The content is serialized in canonical JSON ordered within this implementation, with SHA-256. Each MT19937 stream is addressed by seed, family and replica. For readings, there are also groups, instruments and instants. Sharing addresses across settings controls noise in differences. The schedule doesn't shift the flow. Identity detects accidental changes and does not provide a digital signature.

In `results/lab/runs/`, ignored by Git, each JSON contains a verifiable checkpoint. The log audit.jsonl notes running, resuming or replaying events, UTC time and actual cost in seconds outside of deterministic content. Repeat identity reuses the record. If a stop prior to progress is requested, the engine preserves the history and refuses the request. In the event of interruption, the last incomplete step shall be recalculated from the last remaining barrier. Restart the process after changing code.

The ZIP package of a simulation includes Python code, plan, states, synthetic measurements, version and hashes. Extract on a clean copy of [exact basis](BASE.md) in the same environment and execute the command of README.txt. The real derivatives are at the base. The package does not include the web panel, external sources or individual data. For full distribution use the laboratory branch.

## Reproduction and limitations

~~~sh
python -m unittest discover -s tests/lab -v
python -m retina_lab verify
~~~

The second command verifies [distribution files](../../manifests/lab/release.json), re-analyzes A–C in temporary storage, runs simulations and replay and compares with the reference. In an equal environment, it requires identical hashes. Between environments, compare metrics, decisions and numerical summaries with absolute tolerance of 10⁻¹⁰. This equivalence does not test each point of the trajectory. The parity between different platforms has not been demonstrated. The numeric reference in [results/lab/reference.json](../../results/lab/reference.json) records CPython 3.12.3, Linux x86_64, glibc 2.39, matching the original English edition's hashes on that environment. On other environments, such as CPython 3.12.14 / glibc 2.41, `retina_lab verify` validates equivalent summaries and decisions at `atol 1e-10`.

Optional test `PYTHONPATH=. python tests/lab/browser.py` uses Playwright 1.62.0 and Chromium on a temporary port. Previous regressions follow the [rapid procedure](../phase5/continuation/REPRODUCE.md). The logs document the execution without regeneration of the original studies.

## Dependencies and interoperability

- The discrete solver keeps the historical scheme. [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) would require justifying a continuous ODE and testing equivalence. SciPy is part of the historical environment. The core doesn't require it.
- The scenarios still do not have enough physiological kinetics and units to claim validated representation in [SBML](https://sbml.org/). JSON Protocols do not implement [SED-ML](https://sed-ml.org/). ZIP isn't OMEX. The adoption of [BioSimulators](https://github.com/biosimulators/Biosimulators_utils) requires round-trip testing of models and events.
- No import of [BioModels](https://biomodels.org/). Require publication, license, version, units and reference playback before use. [OME](https://www.openmicroscopy.org/) is relevant when there are authorised optical images and metadata. Future formats have not been installed or certified.
- The interface includes Inter Latin from @fontsource-variable/inter 5.2.8 ([OFL](../../retina_lab/dashboard/inter-LICENSE.txt)) and symbols of lucide-static 0.468.0 ([licenses](../../retina_lab/dashboard/lucide-LICENSE.txt)). Do not load third party libraries in runtime. PyYAML optional uses MIT license. The historical basis does not grant a general permit for the redistribution of studies.

### Discovery release check

The Lab ID includes every Python file under `retina_lab`, even its verifier. The first attempt to update distribution checks changed all three synthetic IDs. In the reference environment this caused a strict replay failure. The original numeric and hash references remain unmodified.

`python -m retina_lab verify` now performs two checks. It rebuilds a temporary copy of the exact Lab inventory with the two original [verifiers](../../manifests/discovery/base) from `b4cdda40f14c38fd26f807b696f5c5aceff90840`, checks each file against the pinned historical receipt and launches the original verifier in that directory. It uses the original strict or tolerance rule according to the runtime. This works without Git or network access.

The [cross-release check](../../retina_discovery/lab_release.py) then runs A–C under each code identity with the same runtime and verifies each native replay. It compares all trajectories, instrument readings, states, decisions, input hashes and empirical reanalyses byte for byte in canonical JSON. Only the verifier checksum, resulting manifest ID and job checksum are excluded from this second comparison. No run or stored identity is rewritten. A difference elsewhere fails verification. The historical line alone describes agreement with the published reference. The current line describes agreement between releases on this machine.
