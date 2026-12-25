"""The Scientist handles protocols and observations. The bench runs in a separate process."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from retina_lab.core.identity import digest, encode, environment

from .. import ROOT, DATA
from ..bench import cost
from .analysis import PLAN, analyze
from .design import assay, select_next
from .ledger import code_hash, event, folder, publish, read, write_once
from .protocol import SCOPE, UNITS, ProtocolSpec, parse, require, validate_primary
from .report import markdown


def _registration(spec):
    p = spec.as_dict()
    return event(
        "preregistration",
        None,
        protocol=p,
        engine_sha256=code_hash(),
        plan=PLAN,
        units=UNITS,
        cost=cost(p),
        wet_assay=assay(p["primary"]),
        stopping="One fixed-size run without replacement. Failed QC prevents unblinding.",
    )


def preregister(root, spec):
    record = _registration(spec)
    path = folder(root, record["protocol"]["id"])
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(not any(path.iterdir()), "Preregistration is immutable. Use a new ID.")
    return publish(path, record)


def _load(path, current=True):
    reg = read(path, "preregistration", None)
    p = reg["protocol"]
    require(p["id"] == path.name, "Study ID mismatch.")
    if current:
        require(
            encode(_registration(ProtocolSpec(p))) == encode(reg),
            "Analysis plan or engine differs from the preregistration.",
        )
    return reg, p


def _bench(p, action, **receipt):
    # The bench cannot read the hypothesis or decision rule. Even in another directory,
    # a different protocol cannot relabel previously inspected data.
    design = {
        k: v for k, v in p.items() if k not in ("hypothesis", "primary", "rivals", "bootstrap")
    }
    design["seed"] = digest(encode(p))
    child = subprocess.run(
        [sys.executable, "-S", "-m", "retina_matrix.bench"],
        cwd=ROOT,
        check=False,
        input=encode(dict(action=action, protocol=design, **receipt)),
        capture_output=True,
        env={"PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
    )
    require(child.returncode == 0, "Bench rejected the run or unblinding request.")
    return parse(child.stdout)


def _passed(p, raw):
    return len(raw["qc"]) == p["batches"] * len(p["models"]) and all(q["passed"] for q in raw["qc"])


def run_study(root, study_id):
    path = folder(root, study_id)
    reg, p = _load(path)
    require(not (path / "run.json").exists(), "Study already run. Use audit for replay.")
    raw = _bench(p, "run")
    require(
        raw.keys() == {"readings", "qc", "cost"} and raw["cost"] == reg["cost"],
        "Observation contract mismatch.",
    )
    return publish(
        path,
        event(
            "run",
            reg["sha256"],
            **raw,
            environment=environment(),
            blinded=True,
            qc_passed=_passed(p, raw),
            time_unit="τ",
        ),
    )


def evaluate_study(root, study_id, *, explore=None):
    path = folder(root, study_id)
    reg, p = _load(path)
    run = read(path, "run", reg["sha256"])
    require(run["environment"] == environment(), "Restore the registered environment before evaluation.")
    previous = run["sha256"]
    classification = "PRÉ-REGISTRADA"
    if explore is not None:
        # Never replace or preempt the primary analysis. Each deviation starts a new branch.
        main = read(path, "evaluation", previous)
        require(
            isinstance(explore, dict) and explore.keys() == {"primary", "hypothesis"},
            "Specify exploratory hypothesis and outcome.",
        )
        validate_primary(explore["primary"], p)
        p = ProtocolSpec(p | explore | {"rivals": None}).as_dict()
        classification = "EXPLORATÓRIA"
        amendment = event(
            "amendment",
            main["sha256"],
            classification=classification,
            primary=p["primary"],
            hypothesis=p["hypothesis"],
            plan=PLAN,
        )
        path = path / ("explore-" + amendment["sha256"])
        require(not path.is_symlink(), "Invalid directory.")
        path.mkdir(exist_ok=True)
        previous = publish(path, amendment)["sha256"]
    raw = {k: run[k] for k in ("readings", "qc", "cost")}
    passed = _passed(p, raw)
    require(run["qc_passed"] == passed, "QC status mismatch.")
    key = _bench(reg["protocol"], "open", receipt=digest(encode(raw))) if passed else None
    analysis = analyze(p, raw, key)
    result = event(
        "evaluation",
        previous,
        analysis=analysis,
        classification=classification,
        blinded=not passed,
        primary=p["primary"],
        hypothesis=p["hypothesis"],
        allocation=key,
        wet_assay=assay(p["primary"]),
    )
    publish(path, result)
    proposal = None if explore is not None else publish(path, _proposal(p, result))
    write_once(path / "report.md", markdown(reg, run, result, proposal))
    return result


def _published(path, command, expected=None):
    # A translation would change the protocol digest, random seed and every receipt.
    from retina_english import historical, source
    original = source() / "manifests/matrix/studies" / path.name
    require(original.is_dir() and not path.is_symlink(), "Unknown published study.")
    require({f.name for f in path.iterdir()} == {f.name for f in original.iterdir()}
            and all(not f.is_symlink() and f.is_file()
                    and f.read_bytes() == (original / f.name).read_bytes()
                    for f in path.iterdir()), "Published study changed.")
    args = ["--expected", expected] if expected is not None else []
    return historical("retina_matrix", "scientist", command, path.name, "--published", *args)


def propose_next(root, study_id):
    path = folder(root, study_id)
    if path.parent.resolve() == (DATA / "studies").resolve():
        return _published(path, "propose")
    reg, p = _load(path)
    run = read(path, "run", reg["sha256"])
    result = read(path, "evaluation", run["sha256"])
    proposal = read(path, "proposal", result["sha256"])
    require(proposal == _proposal(p, result), "Proposal mismatch.")
    return proposal


def _proposal(p, result):
    return event(
        "proposal",
        result["sha256"],
        wet_assay=result["wet_assay"],
        **select_next(p, result["analysis"]),
    )


def list_studies(root):
    summaries = []
    for entry in sorted(Path(root).glob("*")):
        if not entry.is_dir():
            continue
        path = folder(root, entry.name)
        require(
            not (path / "evaluation.json").exists() or (path / "run.json").is_file(),
            "Evaluation without a run.",
        )
        reg, p = _load(path, current=False)
        summary = dict(
            **SCOPE,
            id=p["id"],
            sha256=reg["sha256"],
            hypothesis=p["hypothesis"],
            primary=p["primary"],
            batches=p["batches"],
            technical=p["technical"],
            n_per_group=p["n_per_group"],
            wet_assay=reg["wet_assay"],
            cost=reg["cost"],
            status="PREREGISTERED",
            blinded=True,
            analysis=None,
        )
        if (path / "run.json").exists():
            run = read(path, "run", reg["sha256"])
            summary["status"] = "BLINDED" if run["qc_passed"] else "QC_FAILED"
            if (path / "evaluation.json").exists():
                result = read(path, "evaluation", run["sha256"])
                summary.update(blinded=result["blinded"], analysis=result["analysis"])
                if run["qc_passed"]:
                    summary["status"] = "EVALUATED"
        summaries.append(summary)
    return summaries


def audit_study(root, study_id, expected=None):
    """Replay all events, including exploratory branches, in a clean directory and compare bytes."""
    path = folder(root, study_id)
    if path.parent.resolve() == (DATA / "studies").resolve():
        return _published(path, "audit", expected)
    reg, p = _load(path)
    require(expected is None or expected == reg["sha256"], "Custodian hash mismatch.")
    with TemporaryDirectory() as tmp:
        preregister(tmp, ProtocolSpec(p))
        run_study(tmp, study_id)
        result = evaluate_study(tmp, study_id)
        for branch in sorted(path.glob("explore-*")):
            require(branch.is_dir() and not branch.is_symlink(), "Invalid branch.")
            amendment = read(branch, "amendment", result["sha256"])
            evaluate_study(
                tmp, study_id, explore={k: amendment[k] for k in ("primary", "hypothesis")}
            )
        copy = folder(tmp, study_id)
        files = {f.relative_to(copy) for f in copy.rglob("*") if f.is_file()}
        require(
            files == {f.relative_to(path) for f in path.rglob("*") if f.is_file()}
            and all(
                not (path / f).is_symlink() and (path / f).read_bytes() == (copy / f).read_bytes()
                for f in files
            ),
            "Replay mismatch. Check the environment and file integrity.",
        )
    return dict(
        **SCOPE,
        id=study_id,
        status="PASS",
        files=len(files),
        sha256=reg["sha256"],
        evaluation_sha256=result["sha256"],
    )
