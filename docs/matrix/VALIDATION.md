# Matrix 3.0 · Custody and validation of a holdout set

A reserve is a set of outcomes kept out of development until the predictions are recorded. The [evaluator](../../retina_matrix/validation.py) runs through the command line, separated from the web interface. The process begins with a protocol and ends with a decision for the declared domain. Approval does not incorporate code into the laboratory or authorize clinical use.

## Responsibilities before opening

1. **Custodian.** Check permission, provenance, scale, instrument, population and identity of independent units. Assign a stable, anonymous unit identifier across the entire ledger. Keep both eyes, visits and cuts from the same person together when the unit is the person. Separate training, calibration and testing before any adjustment. Do the same for batches or centers when this independence is part of the scientific question.
2. **Model team.** Set before the test the outcome, the comparator, repeatability, sample size, limits and when abstaining. Use training to adjust and calibration to build 90% predictive intervals. Deliver the plan with predictions and references for all test samples, without outcomes. Keep the research agent without access to the reservation and the database.
3. **- Custodian.** Generates commitment to `commitment` in a private environment. Complete the plan with the hash, check the other artifacts, execute `freeze` and externally archive the plan and its identifier. Use `score` once. Register negative results and abstentions. New adjustments require another independent reserve.
4. **Reviewers.** One person checks the methods and another decides on the application in the field. Both need Unix accounts different from the account you have executed `freeze` and each other. The rejection may occur directly after the evaluation or after the technical opinion.

## Contract for the two JSON files

Use JSON objects in UTF-8, with unique field names and exactly the fields of the example. Mandatory texts have 1 to 500 characters, with no spaces on the tips. Use finite numbers. Do not include names, medical records, personal paths, code or internal states of the simulator.

| Field | Content |
|---|---|
| `study`, `domain`, `instrument`, `endpoint`, `unit` | Same in both files. Choose one unit of measurement per reserve. |
| `scope` | `synthetic` for simulation, `retrospective` for re-analysis, `internal` for internal reserve or `external` to independent external reserve. The first two are never eligible. |
| `permission`, `protocol`, `repeatability` | Reference to authorization, protocol version and evidence of repeatability justifying tolerance. The reviewers shall be responsible for the documentary verification. |
| `source_hash`, `model_hash` | SHA-256 in 64 tiny hexadecimal characters of the reserved collection and the frozen artifact of the model. Preserve the files and the calculation procedure. CLI checks the format of these fields. |
| `target_hash` | Value of `commitment` for the observations of the reservation. The order of the lines and the name of the study do not participate in this hash. Preserve the original types and values, including the distinction between `1` and `1.0`. |
| `train`, `calibration` | Non-empty lists of unique identifiers of independent units. The test groups come from `predictions`. The three partitions must be disjoint. |
| `predictions` | One line by `sample` single, with `group`, comparator forecast in `reference`, `low ≤ prediction ≤ high` and `reason` empty. For abstaining, use `null` in `prediction`, `low` and `high`, report `reason` And keep the numerical reference. |
| `observations` | Private file only. A line with `sample`, `group` and `value` for forecasting, including for abstentions. No sample can be missing, left over or changed groups. |

### Independence between registrations

Use the same unit identifier in `train`, `calibration` or `predictions[].group` whenever the same unit occurs across collections. Identifiers are compared as exact strings, including case. Use distinct identifiers for unrelated units even if local study codes coincide. Keep the correspondence table in private custody. The `sample` identifier distinguishes measurements within one study.

At `freeze`, a single SQLite write transaction checks the candidate against every earlier sealed plan, including plans registered by earlier versions. A new test group cannot occur anywhere in an earlier plan. An earlier test group cannot enter a new training or calibration set. This includes abstentions and registrations awaiting scoring. Changing a study name, source digest or sample identifiers does not release the group. Development units may be reused across studies. Within each study the three partitions remain disjoint.

The check applies to new registrations. It leaves historical plans and decisions unchanged. Audit overlaps between older plans separately before relying on them. The standalone Python function `evaluate` calculates metrics without checking a commitment or ledger. Use `freeze`, `score` and `audit` for a recorded evaluation.

## Reproducible test with synthetic data

At the project root, in Bash with installed dependencies, run the blocks in sequence in the same session. The demo generates both files in the same private folder to facilitate inspection. In production, only the custodian sees the outcome file. The limits and measures below are artificial.

~~~bash
umask 077
D=$(mktemp -d /tmp/matrix-synthetic.XXXXXXXX)
export D
DB="$D/holdouts.sqlite"
python - <<'PY'
import hashlib
import json
import os
from pathlib import Path

d = Path(os.environ["D"])
def save(name, obj):
    data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
    (d / name).write_bytes(data)
    return hashlib.sha256(data).hexdigest()

common = dict(study="demo-01", domain="bancada simulada",
              instrument="leitor virtual", endpoint="sinal", unit="a.u.")
predictions, observations = [], []
for i in range(7):
    for j in range(10):
        key = dict(sample=f"s{i}.{j}", group=f"u{i}")
        predictions.append(dict(**key, reference=0, prediction=1,
                                low=0.9, high=1.1, reason=""))
        observations.append(dict(**key, value=1 if j else 1.15))

source = save("targets.json", dict(**common, observations=observations))
model = save("model.json", dict(constant=1, radius=0.1))
save("draft.json", dict(
    **common, scope="synthetic", permission="synthetic demonstration",
    protocol="demo-v1", repeatability="artificial value for testing",
    source_hash=source, model_hash=model,
    train=["A", "B"], calibration=["C", "D"], predictions=predictions,
    limits=dict(min_groups=5, gain=0.3, mae=0.2, width=0.4,
                coverage=0.05, abstain=0.05)))
PY
~~~

The custodian calculates the commitment and includes it before sealing. Command `commitment` calculates hash of observations sorted by `sample`. The plan is checked for consistency during `score`.

~~~bash
python -m retina_matrix commitment "$D/targets.json" > "$D/commitment.json"
python - <<'PY'
import json
import os
from pathlib import Path

d = Path(os.environ["D"])
plan = json.loads((d / "draft.json").read_bytes())
plan.update(json.loads((d / "commitment.json").read_bytes()))
(d / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
PY
python -m retina_matrix freeze "$DB" "$D/plan.json" > "$D/receipt.json"
ID=$(python -c 'import json,sys; print(json.load(sys.stdin)["id"])' < "$D/receipt.json")
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix score "$DB" "$ID" "$D/targets.json"
python -m retina_matrix audit "$DB" "$ID"
~~~

The first state is `SELADO`. The score should show 70 samples in seven groups, MAE of 0.015, win 1, coverage of 90% And no abstention. Although meeting artificial limits, the reserve ends in `NÃO LIBERADO` Because it's synthetic. The next block verifies that the author himself cannot record the opinion.

~~~bash
if python -m retina_matrix review "$DB" "$ID" technical --note "Independence test"
then
    echo "Unexpected authorship control failure"
else
    echo "Check that the message requires an independent review"
fi
python -m retina_matrix audit "$DB" "$ID"
~~~

### Review of a real reserve

Each reviewer uses the authorized path in `DB` and the identifier filed in `ID` in the session itself. The following commands illustrate decisions conditional on the effective analysis of an eligible real reserve. Use a specific justification without personal data. Do not change the scope of the demonstration to test an approval.

~~~bash
# First reviewer
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix review "$DB" "$ID" technical --note "$TECHNICAL_REVIEW"

# Second reviewer, under a different account, after checking the review
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix review "$DB" "$ID" approve --note "$RATIONALE"
python -m retina_matrix audit "$DB" "$ID"
~~~

If the evidence is insufficient, the alternative before the final decision is `python -m retina_matrix review "$DB" "$ID" reject --note "$REASON"`. The decision closes the reservation. Automated order, authorship and integrity testing uses simulated identifiers in a temporary database and can be repeated with `python -m unittest discover -s tests/matrix -p test_validation.py -v`.

## Reading the criteria

The means are calculated first within the group and then between groups with equal weights. The score requires at least two groups with forecast. MAE, RMSE, bias, gain, coverage and width are conditional on the predictions issued. Positive bias indicates observation greater than forecast. The rate of abstention also includes groups entirely refused. The field `abstained` Counts measures refused. `mean_group_p95` is the mean of 95 percentiles of absolute error within each group with forecast. `worst_absolute` records the worst error among all the measures envisaged. Inspect `groups`, `total_groups` and the reasons before interpreting precision.

The nominal percentile intervals of 95% use 2,000 paired group resamples with seed 3001 and fixed forecasts. The field `ci95.rmse` gives the interval in the unit of the outcome and `ci95.mse` Use the unit squared. The coverage measures the fraction of observations within their intervals per group, then the mean of these fractions. It does not guarantee simultaneous coverage of a complete trajectory. The uncertainty of the model adjustment and the dependency between groups require additional analyses.

| Field `limits` | Passing condition |
|---|---|
| `min_groups` | Number of groups with at least the full minimum forecast, which should be ≥ 2. |
| `gain` | Lower limit of CI of gain in MAE, reference less model, strictly higher than minimum gain ≥ 0. |
| `mae` | Upper limit of CI for MAE strictly below the positive ceiling. |
| `width` | Upper limit of the CI of the mean width less than or equal to the positive ceiling. |
| `coverage` | All coverage CI within 0.90 ± tolerance. The tolerance ranges from 0 to 0.10. |
| `abstain` | Abstention mean observed less than or equal to the maximum, in the range [0, 1). |

Use the outcome unit for gain, error and width. Coverage and abstention are fractions. All criteria should pass to initiate technical review in internal or external scope. Internal approval remains restricted to internal domain. The minimum computational size of two groups does not justify the sample size of one study.

## Safety and traceability limits

- Use a private folder outside the application, public folder and repository. The database is created with mode `0600`. The review of different accounts requires control of managed access to the database and the folder in which SQLite creates transactional files. Even `audit` opens a writing transaction. Keep outcomes in separate directory, exclusive to the custodian. Avoid credentials and personal information in arguments, notes, history and logs.
- The database keeps the full plan, metadata, identifiers, aggregated results and opinions. The outcome file remains in external custody. A hash doesn't anonymize data. It also keeps the commitment in restricted access.
- Within one database, the system also blocks a repeated study, source or target commitment and a second successful score. Renamed aliases, unrecorded related units, restored backups and parallel databases can still conceal overlap. The custodian must keep a single register and verify independence.
- The booking identifier includes the Matrix version and the plan. File the exact software review, dependencies, protocol, authorization, identifier, `score_hash` and opinions in external registration with control of changes. Local hashes detect inconsistencies, but those who control storage can rewrite the history. Unix identity distinguishes accounts and depends on their administration. There's no digital signature, automatic database encryption, or automatic scientific independence verification.
