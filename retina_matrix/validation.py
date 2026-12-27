"""Separate evaluation. The search interface does not open this database or receive targets."""

import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
from contextlib import contextmanager

import numpy as np

from . import VERSION


def encode(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(obj):
    return hashlib.sha256(encode(obj)).hexdigest()


def check(cond, reason):
    if not cond:
        raise ValueError(reason)


def parse(data):
    """Preserve the uniqueness of each field, including nested objects."""

    def unique(pairs):
        obj = dict(pairs)
        check(len(obj) == len(pairs), "Chave JSON duplicada.")
        return obj

    return json.loads(data, object_pairs_hook=unique)


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def text(v):
    return isinstance(v, str) and 0 < len(v) <= 500 and v == v.strip()


def exact(obj, names):
    check(isinstance(obj, dict) and set(obj) == set(names.split()), "Campos ausentes ou inesperados.")


def groups(train, calibration, test):
    check(
        all(
            isinstance(a, list) and a and all(text(x) for x in a) and len(set(a)) == len(a)
            for a in [train, calibration, test]
        ),
        "Unidades ausentes ou duplicadas.",
    )
    check(
        len(set(train + calibration + test)) == sum(map(len, [train, calibration, test])),
        "Unidade em mais de uma partição.",
    )


def validate(plan):
    """The contract accepts one-off estimates, never targets, latent status or code."""
    exact(
        plan,
        "study domain instrument endpoint unit scope source_hash model_hash target_hash permission protocol repeatability train calibration predictions limits",
    )
    for key in "study domain instrument endpoint unit permission protocol repeatability".split():
        check(text(plan[key]), "Metadados incompletos.")
    for k in ("model_hash", "source_hash", "target_hash"):
        v = plan[k]
        check(text(v) and len(v) == 64 and all(c in "0123456789abcdef" for c in v), "Hash inválido.")
    check(
        plan["scope"] in ("synthetic", "retrospective", "internal", "external"), "Escopo desconhecido."
    )
    limits = plan["limits"]
    exact(limits, "min_groups gain mae width coverage abstain")
    check(
        all(number(x) for x in limits.values())
        and type(limits["min_groups"]) is int
        and limits["min_groups"] >= 2
        and min(limits["width"], limits["mae"]) > 0
        and limits["gain"] >= 0
        and 0 <= limits["abstain"] < 1
        and 0 <= limits["coverage"] <= 0.1,
        "Limites inválidos.",
    )
    predictions = plan["predictions"]
    check(isinstance(predictions, list) and predictions, "Sem previsões.")
    samples = set()
    units = set()
    for p in predictions:
        exact(p, "sample group reference prediction low high reason")
        check(text(p["sample"]) and text(p["group"]) and p["sample"] not in samples, "Chave ambígua.")
        samples.add(p["sample"])
        units.add(p["group"])
        check(number(p["reference"]), "Referência ausente.")
        if p["prediction"] is None:
            check(
                text(p["reason"]) and p["low"] is None and p["high"] is None, "Justifique a abstenção."
            )
        else:
            check(
                p["reason"] == ""
                and all(number(p[k]) for k in ("prediction", "low", "high"))
                and p["low"] <= p["prediction"] <= p["high"],
                "Previsão ou intervalo inválido.",
            )
    groups(plan["train"], plan["calibration"], sorted(units))


def evaluate(plan, truth):
    """One line per measure. Resample whole units with equal weight."""
    validate(plan)
    exact(truth, "study domain instrument endpoint unit observations")
    for k in "study domain instrument endpoint unit".split():
        check(truth[k] == plan[k], "Domínio, protocolo ou escala divergente.")
    expected = {p["sample"]: p for p in plan["predictions"]}
    by_group = {}
    refused = {}
    check(isinstance(truth["observations"], list), "Observações inválidas.")
    for r in truth["observations"]:
        exact(r, "sample group value")
        check(text(r["sample"]) and r["sample"] in expected, "Observação duplicada ou inesperada.")
        p = expected.pop(r["sample"])
        g = p["group"]
        check(r["group"] == g and number(r["value"]), "Unidade divergente ou observação inválida.")
        refused.setdefault(g, []).append(p["prediction"] is None)
        if p["prediction"] is None:
            continue
        y = r["value"]
        err = y - p["prediction"]
        by_group.setdefault(g, []).append(
            [
                abs(err),
                abs(y - p["reference"]),
                err,
                err**2,
                int(p["low"] <= y <= p["high"]),
                p["high"] - p["low"],
            ]
        )
    check(not expected, "Faltam observações. Não excluir casos silenciosamente.")
    n = len(by_group)
    check(n >= 2, "Menos de duas unidades com previsões.")
    errors = [np.asarray(by_group[g])[:, 0] for g in sorted(by_group)]
    a = np.array([np.mean(by_group[g], axis=0) for g in sorted(by_group)])
    # The metrics are conditional on the recorded predictions and the evaluable cases.
    a = np.column_stack((a, a[:, 1] - a[:, 0]))
    means = a.mean(axis=0)
    rng = np.random.default_rng(3001)
    boot = []
    for _ in range(100):
        boot.append(a[rng.integers(n, size=(20, n))].mean(axis=1))
    intervals = np.quantile(np.concatenate(boot), [0.025, 0.975], axis=0)
    rate = float(np.mean([np.mean(v) for v in refused.values()]))
    limits = plan["limits"]
    criteria = {
        "size": n >= limits["min_groups"],
        "gain": bool(intervals[0, 6] > limits["gain"]),
        "error": bool(intervals[1, 0] < limits["mae"]),
        "abstention": rate <= limits["abstain"],
        "width": bool(intervals[1, 5] <= limits["width"]),
        "coverage": bool(
            intervals[0, 4] >= 0.9 - limits["coverage"] and intervals[1, 4] <= 0.9 + limits["coverage"]
        ),
    }
    eligible = all(criteria.values()) and plan["scope"] in ("internal", "external")
    return dict(
        scope=plan["scope"],
        groups=n,
        total_groups=len(refused),
        samples=len(plan["predictions"]),
        mae=means[0],
        reference_mae=means[1],
        bias=means[2],
        rmse=math.sqrt(means[3]),
        gain=means[6],
        mean_group_p95=float(np.mean([np.quantile(e, 0.95) for e in errors])),
        worst_absolute=float(max(e.max() for e in errors)),
        abstained=sum(sum(group) for group in refused.values()),
        coverage=means[4],
        width=means[5],
        abstention=rate,
        criteria=criteria,
        ci95={"rmse": np.sqrt(intervals[:, 3]).tolist()}
        | {
            name: intervals[:, j].tolist()
            for j, name in enumerate(["mae", "reference", "bias", "mse", "coverage", "width", "gain"])
        },
        eligible=eligible,
        decision="REVISÃO NECESSÁRIA" if eligible else "NÃO LIBERADO",
    )


@contextmanager
def ledger(path):
    """The parent directory must be private and external to the publication."""
    path = Path(path)
    if not path.exists():
        path.touch(mode=0o600, exist_ok=False)
    con = sqlite3.connect(path, timeout=30)
    con.row_factory = sqlite3.Row
    try:
        with con:
            con.execute("BEGIN IMMEDIATE")
            con.execute("""CREATE TABLE IF NOT EXISTS frozen(
            id TEXT PRIMARY KEY, study TEXT UNIQUE, source TEXT UNIQUE, targets TEXT UNIQUE, plan BLOB, owner INTEGER, sealed TEXT DEFAULT CURRENT_TIMESTAMP,
            truth_hash TEXT, score BLOB, score_hash TEXT, opened TEXT)""")
            con.execute("""CREATE TABLE IF NOT EXISTS opinions(
            id TEXT, step TEXT, actor INTEGER, note TEXT, seal TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(id,step), UNIQUE(id,actor))""")
            yield con
    finally:
        con.close()


def _partitions(plan):
    """Unit aliases are global within this ledger, including abstained groups."""
    development = set(plan["train"]) | set(plan["calibration"])
    test = {p["group"] for p in plan["predictions"]}
    return development, test


def _check_reservation(con, plan):
    # Check the original sealed plans inside the same write transaction as the
    # insert. This also covers older ledgers without a separate group index.
    development, test = _partitions(plan)
    for row in con.execute("SELECT id FROM frozen"):
        _, prior = read(con, row["id"])
        prior_development, prior_test = _partitions(prior)
        check(
            test.isdisjoint(prior_development)
            and test.isdisjoint(prior_test)
            and development.isdisjoint(prior_test),
            "A held-out unit overlaps another registration in this ledger.",
        )


def freeze(path, plan):
    validate(plan)
    uid = digest([VERSION, plan])
    with ledger(path) as con:
        check(
            not con.execute(
                "SELECT 1 FROM frozen WHERE study=? OR source=? OR targets=?",
                (plan["study"], plan["source_hash"], plan["target_hash"]),
            ).fetchone(),
            "Reserva já registrada. Novos ajustes exigem outra reserva.",
        )
        _check_reservation(con, plan)
        con.execute(
            "INSERT INTO frozen(id,study,source,targets,plan,owner) VALUES(?,?,?,?,?,?)",
            (uid, plan["study"], plan["source_hash"], plan["target_hash"], encode(plan), os.getuid()),
        )
    return dict(id=uid, status="SELADO")


def read(con, uid):
    row = con.execute("SELECT * FROM frozen WHERE id=?", (uid,)).fetchone()
    check(row is not None, "Reserva inexistente.")
    obj = parse(row["plan"])
    validate(obj)
    check(digest([VERSION, obj]) == uid, "Divergência no plano selado.")
    check(
        (row["study"], row["source"], row["targets"])
        == (obj["study"], obj["source_hash"], obj["target_hash"]),
        "Chaves da reserva divergentes.",
    )
    present = [row[k] is not None for k in ("score", "opened", "score_hash", "truth_hash")]
    check(all(present) or not any(present), "Resultado incompleto.")
    if row["score"] is not None:
        check(row["truth_hash"] == obj["target_hash"], "Conjunto de teste divergente.")
        check(
            digest([uid, row["truth_hash"], json.loads(row["score"])]) == row["score_hash"],
            "Divergência no resultado.",
        )
    chain = row["score_hash"]
    prev = None
    for opinion in con.execute("SELECT * FROM opinions WHERE id=? ORDER BY rowid", (uid,)):
        who, step, note = opinion["actor"], opinion["step"], opinion["note"]
        check(
            chain
            and type(who) is int
            and who != row["owner"]
            and text(note)
            and step
            in (
                ("technical", "reject")
                if prev is None
                else ("approve", "reject")
                if prev == "technical"
                else ()
            ),
            "Ordem ou autoria dos pareceres inválida.",
        )
        check(
            step == "reject"
            or (obj["scope"] in ("internal", "external") and json.loads(row["score"])["eligible"]),
            "Aprovação inelegível.",
        )
        chain = digest([chain, who, step, note])
        check(chain == opinion["seal"], "Parecer divergente.")
        prev = step
    return row, obj


def target_digest(truth):
    # Commitment of the custodian, regardless of the name of the campaign and the order of entry.
    exact(truth, "study domain instrument endpoint unit observations")
    observations = truth["observations"]
    check(isinstance(observations, list) and observations, "Reserva vazia.")
    seen = set()
    for r in observations:
        exact(r, "sample group value")
        check(text(r["sample"]) and text(r["group"]) and number(r["value"]), "Resposta inválida.")
        check(r["sample"] not in seen, "Amostra repetida.")
        seen.add(r["sample"])
    return digest(sorted(observations, key=lambda r: r["sample"]))


def score(path, uid, truth_path):
    with ledger(path) as con:
        row, plan = read(con, uid)
        check(row["score"] is None, "Reserva já aberta. Não reutilizar.")
        truth = parse(Path(truth_path).read_bytes())
        code = target_digest(truth)
        check(code == plan["target_hash"], "Respostas divergentes do compromisso prévio.")
        result = evaluate(plan, truth)
        con.execute(
            """UPDATE frozen SET truth_hash=?,score=?,score_hash=?,opened=CURRENT_TIMESTAMP WHERE id=?""",
            (code, encode(result), digest([uid, code, result]), uid),
        )
    return result


def review(path, uid, step, note):
    check(text(note) and step in ("technical", "approve", "reject"), "Parecer inválido.")
    actor = os.getuid()
    with ledger(path) as con:
        row, plan = read(con, uid)
        check(
            row["owner"] != actor and row["score"] is not None,
            "É necessário um parecer independente após avaliação.",
        )
        previous = con.execute("SELECT * FROM opinions WHERE id=?", (uid,)).fetchall()
        check(
            all(r["step"] == "technical" and r["actor"] != actor for r in previous),
            "Decisão encerrada ou responsável repetido.",
        )
        check(
            step == "reject" or json.loads(row["score"])["eligible"],
            "Critérios de liberação não atendidos.",
        )
        check(step == "reject" or (step == "approve") == bool(previous), "Ordem de revisão inválida.")
        prior = previous[0]["seal"] if previous else row["score_hash"]
        seal = digest([prior, actor, step, note])
        con.execute(
            "INSERT INTO opinions(id,step,actor,note,seal) VALUES(?,?,?,?,?)",
            (uid, step, actor, note, seal),
        )
    return audit(path, uid)


def audit(path, uid):
    with ledger(path) as con:
        row, plan = read(con, uid)
        opinions = [
            dict(r) for r in con.execute("SELECT * FROM opinions WHERE id=? ORDER BY rowid", (uid,))
        ]
        result = json.loads(row["score"]) if row["score"] else None
        status = "SELADO" if result is None else result["decision"]
        if opinions:
            status = {
                "technical": "AGUARDA DECISÃO",
                "reject": "REJEITADO",
                "approve": "APROVADO NO DOMÍNIO",
            }[opinions[-1]["step"]]
        return dict(
            id=uid,
            scope=plan["scope"],
            status=status,
            opinions=opinions,
            score=result,
            score_hash=row["score_hash"],
            sealed=row["sealed"],
            opened=row["opened"],
        )
