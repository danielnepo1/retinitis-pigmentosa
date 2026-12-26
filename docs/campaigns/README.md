# Retina Lab 2 · Autonomous campaigns and Matrix

The agent proposes a quantitative question, records competing predictions before measurement, calls the v1 engine, analyzes observations alone and chooses the next design. It then searches for alternative equations in isolation and displays published evidence separately. The program runs locally without external credentials or an AI API. Candidate fitting runs without network access.

[Results and limits](REPORT.md) · [Matrix](MATRIX.md) · [Instruments](INSTRUMENTS.md) · [Evidence](EVIDENCE.md) · [Candidate models](CANDIDATES.md) · [Resumption](RESILIENCE.md) · [Server](SERVER.md)

## Open the laboratory

Use a full copy of this Linux revision with CPython 3.12 and libseccomp.so.2. On Windows use Linux via WSL2. Run at the root of the repository.

~~~sh
python -m retina_lab verify
python -m retina_campaigns serve
~~~

Open the [local dashboard](http://127.0.0.1:3000/). Select **New campaign** and choose **Photoreceptor energy**. The defaults allow up to 30 simulations across five models. View the queue in **Campaigns**. Closing the tab leaves the process active while the service runs. A fresh copy starts with no history. To load the six examples from the report in a separate directory, stop the other server or choose a different port and run these commands.

~~~sh
python tests/campaigns/reference.py --print-json --populate retina_campaigns/runtime/examples
python -m retina_campaigns --home retina_campaigns/runtime/examples serve --port 3001
~~~

Open the [examples](http://127.0.0.1:3001/). In **3D Matrix**, choose two campaign assays, adjust the time and change the layers. The bar under the retina shows the synthetic averages of the selected scenarios A and B. Each chart has its own channel, control and scale. The IDUA map has two regional static measurements of healthy RPE. In **Discoveries**, check the limitations before interpreting the results. In **Instruments**, see why an assay remains blocked.

The [v1 bench](http://127.0.0.1:3000/v1) preserves its projects, protocols, notebooks, reanalyses, controls and history. Campaigns use their own area. The base is [855a66f](https://github.com/danielnepo1/retinose-pigmentar/commit/855a66f205cfa989ec3143350c77e8f6523439ee), with the integration of v1 into separate review. Previous folders, data and hashes are preserved.

## Configure Autonomy

| Mission | Question | Default limit | Minimum for three full levels |
|---|---|---:|---:|
| A | Does changing RHO trafficking change the signal in the model? | 8 | 3 |
| B | At what increment do ATP predictions from M0 to M4 diverge? | 30 | 15 |
| C | Does the glial marker identify the cell fate? | 8 | 3 |
| D | What relationships emerge when measuring all three domains together? | 42 | 21 |

The validation of equations requires at least three distinct intensities per mechanism with sufficient temporal coverage. A smaller budget generates a partial report on coverage. The agent may refrain from proposing equations. Synthetic time τ takes values 0 to 4. The series do not convert it into physiological time.

- **Adaptative** explores larger width intervals and greater variation observed. **Fixed Grid** Use the width. **Random** draw points without replacement. The three-strategy test uses the same seed and budget. The adaptive strategy is experimental.
- **Continuous execution** accepts 1 to 30 campaigns per series and range from 0 to 168 hours between completion and next start. Zero starts the next cycle as soon as there's a vacancy. The initial seed increases one unit per cycle. Plans, versions and comparators have been frozen since the series was created. The result of one cycle does not replace the controls of the next.
- **Pause** takes effect between operations. A measurement initiated may end. Pausing before publishing the report prevents completion until resumption. Canceling a series saves already completed results. Failure, blocking or canceling a campaign interrupt dependents. Restarting the service recovers queue on disk. If the version has changed, the resume is blocked.
- **Limits** per campaign include 1 to 100 simulations, 2 to 32 replicates, 1 to 3,600 CPU seconds, 1 to 512 MiB of data and 128 to 2,048 MiB of address space for the worker. Defaults are 8 replicates, seed 42, 120 s, 64 MiB and 512 MiB. Use one worker per directory. CPU and volume of results are accounted for per operation. They include logical checkpoints and the report, excluding file system and database overhead. The dedicated installation adds operating system limits.
- The service awaits further instructions when there is no work. The installation [on Linux server](SERVER.md) uses separate services, authentication, HTTPS proxy, monitoring and restoration. A suspended machine only resumes research when it returns.

## Command line

The subcommand `run` queues a campaign and works until the queue is empty. Use `create` or `series` when the server is already active. The identifier of a series is the one from the first campaign. Replace the names in capital letters with the displayed identifiers. Always use the same option `--home DIRECTORY` before the subcommand, or the variable `RETINA_HOME`. Default is in `retina_campaigns/runtime`, excluded from Git.

~~~sh
python -m retina_campaigns run A --limit 8
python -m retina_campaigns create B --policy adaptive --replicas 8 --seed 42
python -m retina_campaigns series C --cycles 3 --hours 24
python -m retina_campaigns list
python -m retina_campaigns pause ID
python -m retina_campaigns resume ID
python -m retina_campaigns cancel-series SERIES_ID
python -m retina_campaigns worker --once
python -m retina_campaigns show ID
python -m retina_campaigns evidence D
python -m retina_campaigns library "rhodopsin trafficking"
python -m retina_campaigns compare ID1 ID2 ID3
python -m retina_campaigns replay ID
python -m retina_campaigns worker --once
python -m retina_campaigns export ID campaign.zip
python -m retina_campaigns verify campaign.zip
~~~

The ZIP includes plan, identities, aggregated measurements, decisions, references, report and audit. The verification uses the same revision, data, Python, architecture and libc. It recomputes the simulations in temporary directory and checks the scientific hash. The operational history includes declared names and opinions, outside the scientific hash. Check your privacy and destination before sharing the file.

## Review a candidate

In **Review**, open an equation to check training, holdout, transformation, errors, residuals and abstentions. A technical officer checks the package and records the opinion by CLI in a controlled access environment.

~~~sh
python -m retina_campaigns review ID PROPOSAL technical --actor "REVIEWER" --note "REVIEW"
~~~

After reloading the page, another person registers approval or rejection with justification. Only successful exploratory candidates are eligible. The final decision of that record is permanent. A pass enables comparison in new campaigns in the same edition. The v1 integrator, the sources and campaigns already created remain intact. Declared names require organizational access control. The agent does not issue technical advice or approve equations.

## Interfaces and verification

- `GET /v2/config` and `GET /v2/status` show configuration, queue and pulse. `GET /v2/campaigns/ID` includes plan, measurements and notebook. `GET /v2/export/ID.zip` requires a completed run. The local library is in `/v2/library?q=...`, the reports on `/v2/evidence/A` to `D` and the instrumental audit in `/v2/instruments/rho`.
- POST requests use JSON and header `X-Retina: 2`. `/v2/campaigns` accepts at minimum `{"mission":"B"}`. To `/v2/series`, use `{"plan":{"mission":"C"},"cycles":3,"hours":24}`. Actions are under `/v2/campaigns/ID/` with `pause`, `resume`, `cancel`, `replay` or `review`. `/v2/series/ID/cancel` stops the series. `/v2/compare` accepts field `ids` with two to three different identifiers.
- Interface and execution services use the same local SQLite folder in WAL. Only the worker accesses the states via the v1 scheduler. A divergent reproduction blocks the conclusion. [Mechanism and resilience testing](RESILIENCE.md).

~~~sh
python -m unittest discover -s tests/lab -q
python -m unittest discover -s tests/campaigns -q
python tests/campaigns/restart.py
python tests/campaigns/reference.py --print-json
python tests/campaigns/benchmark.py
~~~

### Reproduce the six historical campaigns

`--print-json` runs the six plans in this edition and prints their results. The strict comparison without this flag checks the complete historical record, including code and environment identities. The [reference](../../manifests/campaigns/reference.json) belongs to commit `f5bc61f472635c2163e1f017805d669d3b6659de`. Use a clean, separate copy of that commit on the pinned environment for the strict check.

~~~sh
original=$(mktemp -d)
git archive f5bc61f472635c2163e1f017805d669d3b6659de | tar -x -C "$original"
(cd "$original" && python tests/campaigns/reference.py)
~~~

The strict replay passed for all 148 simulations at that commit. The later instrument change in `e228052` classified zero after quantization. On the English baseline `2af15ea`, each of the three B plans and the D plan had 36 more usable readings than the historical reference. Comparing that baseline with the [holdout correction](CANDIDATES.md) reproduced every field in the six-plan summary except `seal` and `checksum`, which include the code identity. The historical file remains unchanged.

The additional test `python tests/campaigns/browser.py` uses local Playwright and Chromium. The interface distributes Three.js, Lucide icons and Inter font with licenses in [web](../../retina_campaigns/web) and [dashboard](../../retina_lab/dashboard). Running the lab does not require Playwright.
