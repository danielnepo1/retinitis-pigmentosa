"""Public, aggregate-only study dossier. Never open the private Matrix ledger."""

from hashlib import sha256
from pathlib import Path

from retina_matrix.validation import check, digest
from retina_origins.registry import registry

from . import DATA, DOCS, read, transfer
from . import composition, design, heterogeneity, network, priorities, selectivity, single_cell
from .history import read_history
from .extract import extract

CYCLE2_HEAD = "11469fd144fa611c338b111b18c6d4d2cdfac93902d56be0b19f6318bd0580ef"


HISTORY_HEAD = "4f906588a0036d7592f9b51b1fbad636ade972517ca3608101b435276e3f3d69"


def replay(rd10, p23h):
    """Recompute the locked comparison from exact source archives in memory."""
    training = extract(transfer.TRAIN, rd10)
    frozen = read("prediction")
    check(digest(transfer.forecast(training)) == digest(frozen), "Forecast mismatch")
    result = transfer.evaluate(training, extract(transfer.TEST, p23h), frozen)
    check(digest(result) == digest(read("result")), "D01 replay mismatch")
    return result


def verify_summary(prediction, result):
    """Check aggregate arithmetic and provenance without claiming a raw replay."""
    check(prediction["protocol_sha256"] == sha256((DOCS / "PROTOCOL.md").read_bytes()).hexdigest()
          and prediction["model_sha256"] == sha256(Path(transfer.__file__).read_bytes()).hexdigest()
          and prediction["controls"] == transfer.controls()
          and digest(prediction) == result["forecast_sha256"], "D01 freeze mismatch")
    d, y = prediction["prediction"], result["observed"]
    check(d == result["prediction"] and abs(y-d) == result["error"]
          and abs(y) == result["reference_error"] and abs(y-d/2) == result["attenuated_error"]
          and transfer.gain(y, d) == result["gain"]
          and result["gain_ci"][0] <= result["gain_ci"][1]
          and transfer.decision(result["gain_ci"]) == result["verdict"], "D01 score mismatch")


def dossier():
    prediction, result = read("prediction"), read("result")
    verify_summary(prediction, result)
    questions = read("questions") | {"D03": read("d03_question"), "D04": read("cycle3/d04_question")}
    cells = read("d03_result")
    single_cell.verify(cells)
    sources = single_cell.sources()
    history = read_history(DATA / "history", expected_head=HISTORY_HEAD)
    check(digest(history[6]) == CYCLE2_HEAD, "Historical decision chain mismatch")
    regional = read("cycle3/regional")
    source = {k: regional[k] for k in ("protocol_sha256", "inputs")}
    artifacts = {("D04", "EXPLORATORY"): source, ("D04", "REPORTED"): regional,
                 ("D01", "FROZEN"): prediction, ("D01", result["verdict"]): result,
                 ("D03", "EXPLORATORY"): sources, ("D03", "REPORTED"): cells}
    artifacts.update({(key, "PROPOSED"): q for key, q in questions.items()})
    check(len(history) == len(artifacts), "Incomplete decision history")
    for event in history:
        key, status = event["id"], event["status"]
        check(event["question"] == questions[key]["qid"] and
              event["artifact"] == digest(artifacts[(key, status)]), "Unlinked decision")
        if status == "EXPLORATORY":
            check(event["inputs"] == [sources["series"] if key == "D03" else "GSE203481"], "Exploratory partition mismatch")
        if status == "FROZEN":
            check(event["inputs"] == [prediction["train"]] and
                  event["targets"] == [prediction["test"]], "Partition mismatch")
    states = {event["id"]: event["status"] for event in history}
    studies = {key: dict(q, status=states[key]) for key, q in questions.items()}
    bulk, extra = read("heterogeneity"), read("selectivity")
    heterogeneity.verify(bulk)
    selectivity.verify(extra, cells)
    return dict(studies=studies, result=result, history=history, heterogeneity=bulk,
                single_cell=cells, selectivity=extra, composition=composition.screen(),
                single_cell_sources=sources)


def preregistration():
    """Read only reviewed aggregates. The public panel never runs a matrix reader."""
    from .c4_common import G4, G6, LOCKS
    record = read("cycle4/prereg_bench")
    states = {row["id"]: row["class"] for row in record["ledger"]}
    check(G4["gate"] == G6["gate"] == "BLOCKED" and record["protocols"] == LOCKS
          and record["clinical_n"] == record["CALIBRADO"] == 0
          and record["history"] == {"class": "BLOCKED", "screened": 16, "eligible": 0}
          and states == {"G4": "BLOCKED", "G6": "BLOCKED", "D01": "REFUTED", "D02": "BLOCKED",
                         "Chen S02": "BLOCKED", "OCT-980": "BLOCKED", "D03": "F2", "C3-H01": "HYPOTHESIS"}
          and len(states) == len(record["ledger"])
          and {row["gate"] for row in record["scenarios"]} == {"G4", "G6"}
          and all(row["class"] == "F1" and row["observed"] == row["expected"]
                  for row in record["scenarios"]), "Cycle 4 pre-registration mismatch")
    return record


def panel():
    from .structure import load
    from .cycle3 import review
    public = dossier()
    questions = {
        key: dict(title=q["pergunta"], rationale=q["motivo"], evidence=q["evidencia"],
                  rivals=q["rivais"], observable=q["medidas"], falsifier=q["refutar"],
                  pmids=q["pmids"])
        for key, q in registry()["questions"].items()
    }
    return dict(**public, cycle3=review(public, questions), cycle4=preregistration(),
                questions=questions, network=network.build(), structure=load(),
                design=design.analyze(), priorities=priorities.rank(), weights=priorities.WEIGHTS)
