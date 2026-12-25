"""O Cientista manipula protocolos e observações. A bancada vive em outro processo."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from retina_lab.core.identity import digest, encode, environment

from .. import ROOT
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
        stopping="Uma corrida de tamanho fixo. Sem reposição. QC reprovado bloqueia a abertura.",
    )


def preregister(root, spec):
    record = _registration(spec)
    path = folder(root, record["protocol"]["id"])
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(not any(path.iterdir()), "Pré-registro imutável. Use um novo ID.")
    return publish(path, record)


def _load(path, current=True):
    reg = read(path, "preregistration", None)
    p = reg["protocol"]
    require(p["id"] == path.name, "ID de estudo divergente.")
    if current:
        require(
            encode(_registration(ProtocolSpec(p))) == encode(reg),
            "Plano ou motor divergente do registro.",
        )
    return reg, p


def _bench(p, action, **receipt):
    # A bancada não lê a tese nem a regra de decisão. Um contrato diferente, mesmo
    # em outro diretório, não pode rebatizar os dados já inspecionados de um estudo.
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
    require(child.returncode == 0, "Bancada recusou a corrida ou a abertura.")
    return parse(child.stdout)


def _passed(p, raw):
    return len(raw["qc"]) == p["batches"] * len(p["models"]) and all(q["passed"] for q in raw["qc"])


def run_study(root, study_id):
    path = folder(root, study_id)
    reg, p = _load(path)
    require(not (path / "run.json").exists(), "Corrida já realizada. Use audit para reproduzir.")
    raw = _bench(p, "run")
    require(
        raw.keys() == {"readings", "qc", "cost"} and raw["cost"] == reg["cost"],
        "Contrato de observação divergente.",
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
    require(run["environment"] == environment(), "Restaure o ambiente registrado antes de avaliar.")
    previous = run["sha256"]
    classification = "PRÉ-REGISTRADA"
    if explore is not None:
        # Nunca substituir ou antecipar a análise primária. Cada desvio abre um ramo.
        main = read(path, "evaluation", previous)
        require(
            isinstance(explore, dict) and explore.keys() == {"primary", "hypothesis"},
            "Especifique hipótese e desfecho exploratórios.",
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
        require(not path.is_symlink(), "Diretório inválido.")
        path.mkdir(exist_ok=True)
        previous = publish(path, amendment)["sha256"]
    raw = {k: run[k] for k in ("readings", "qc", "cost")}
    passed = _passed(p, raw)
    require(run["qc_passed"] == passed, "QC divergente.")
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


def propose_next(root, study_id):
    path = folder(root, study_id)
    reg, p = _load(path)
    run = read(path, "run", reg["sha256"])
    result = read(path, "evaluation", run["sha256"])
    proposal = read(path, "proposal", result["sha256"])
    require(proposal == _proposal(p, result), "Proposta divergente.")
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
            "Avaliação sem corrida.",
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
    """Recriar inclusive os ramos exploratórios em diretório limpo e comparar os bytes."""
    path = folder(root, study_id)
    reg, p = _load(path)
    require(expected is None or expected == reg["sha256"], "Hash do custodiante divergente.")
    with TemporaryDirectory() as tmp:
        preregister(tmp, ProtocolSpec(p))
        run_study(tmp, study_id)
        result = evaluate_study(tmp, study_id)
        for branch in sorted(path.glob("explore-*")):
            require(branch.is_dir() and not branch.is_symlink(), "Ramo inválido.")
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
            "Replay divergente. Confira o ambiente e a integridade dos arquivos.",
        )
    return dict(
        **SCOPE,
        id=study_id,
        status="PASS",
        files=len(files),
        sha256=reg["sha256"],
        evaluation_sha256=result["sha256"],
    )
