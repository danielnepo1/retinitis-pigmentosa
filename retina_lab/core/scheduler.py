"""Agendamento serial por barreiras virtuais, checkpoints atômicos e replay."""

import fcntl
import io
import json
import re
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from retina_lab import ROOT
from retina_lab.analysis.validation import summarize
from retina_lab.biology.state import advance, initial_units
from retina_lab.core.experiment import validate
from retina_lab.core.identity import digest, encode, manifest, stream
from retina_lab.equipment.registry import CATALOG
from retina_lab.evidence.registry import check_inputs

DEFAULT = ROOT / "resultados/lab/runs"


def freeze(protocol):
    p = validate(protocol)
    hashes = check_inputs(p["model_id"])
    m = manifest(p, hashes)
    if hashes != m["dataset_hashes"]:
        raise ValueError("Fontes alteradas durante o congelamento")
    return m


def start(m):
    p = m["protocol"]
    return dict(
        manifest=m,
        states=initial_units(p),
        readings=[],
        events=[],
        calibration={k: CATALOG[k].calibrate() for k in p["instrument_ids"]},
        clock=0,
        completed=False,
    )


def tick(job):
    p = job["manifest"]["protocol"]
    key, seed = p["model_id"], p["seed"]
    times = p["observation_schedule"]
    i = len(job["events"])
    t = times[i]
    event = dict(time=t, virtual_start=job["clock"], order=i, operations=[])
    if i > 0:
        for unit, x in job["states"].items():
            job["states"][unit] = advance(
                key,
                x,
                t - times[i - 1],
                p["intervention_or_parameter_change"]["strength"],
                p["mechanism"],
                unit.split(":")[1],
            )
        event["operations"].append("evolução")
    for code in sorted(p["instrument_ids"]):
        device = CATALOG[code]
        job["clock"] += device.duration
        for unit, x in sorted(job["states"].items()):
            replica, group = unit.split(":")
            rng = stream(seed, key, code, replica, group, t)
            if code == "nad" and p["mechanism"] in ("M0", "M1"):
                x = {}  # Redox não representado.
            result = device.execute(x, rng, job["calibration"][code])
            job["readings"].append(
                dict(result, time=t, replica=int(replica), group=group, virtual_ready=job["clock"])
            )
        event["operations"].append(code)
    if not i:
        event["operations"].append("ativação após basal")
    if len(job["readings"]) > p["resource_budget"]["max_readings"]:
        raise ValueError("Orçamento excedido")
    job["events"].append(dict(event, virtual_end=job["clock"]))
    if t == times[-1]:
        job["analysis"] = summarize(p, job["readings"])
        job["completed"] = True


def verify(job, uid):
    payload = {k: v for k, v in job.items() if k != "sha256"}
    if job["manifest"]["id"] != uid or digest(encode(payload)) != job["sha256"]:
        raise ValueError("Checkpoint corrompido")
    return job


def location(uid, store):
    if not re.fullmatch("[0-9a-f]{64}", uid):
        raise ValueError("Identificador inválido")
    return Path(store) / (uid + ".json")


def read(uid, store=DEFAULT):
    return verify(json.loads(location(uid, store).read_bytes()), uid)


def run(protocol, store=DEFAULT, until=4):
    if type(until) is not int or not 0 <= until <= 4:
        raise ValueError("Tempo de parada inválido")
    m = freeze(protocol)
    uid = m["id"]
    path = location(uid, store)
    path.parent.mkdir(parents=True, exist_ok=True)
    with (path.parent / "queue.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        begin = time.perf_counter()
        if path.exists():
            job = read(uid, store)
            if job["events"][-1]["time"] > until:
                raise ValueError("Checkpoint já ultrapassou a parada pedida. Histórico preservado.")
            if job["manifest"] != m:
                raise ValueError("Identidade incompatível")
        else:
            job = start(m)
        previous = len(job["events"])
        while (
            not job["completed"] and m["protocol"]["observation_schedule"][len(job["events"])] <= until
        ):
            tick(job)
            job.pop("sha256", None)
            job["sha256"] = digest(encode(job))
            temp = path.with_suffix(".tmp")
            temp.write_bytes(encode(job))
            temp.replace(path)
        log(store, uid, "run", begin, previous, len(job["events"]))
        return job


def log(store, uid, action, begin, before, after):
    row = dict(
        id=uid,
        action=action,
        utc=datetime.now(timezone.utc).isoformat(),
        seconds=time.perf_counter() - begin,
        steps_before=before,
        steps_after=after,
    )
    with (Path(store) / "audit.jsonl").open("ab") as f:
        f.write(encode(row) + b"\n")


def replay(uid, store=DEFAULT):
    begin = time.perf_counter()
    old = read(uid, store)
    m = freeze(old["manifest"]["protocol"])
    if m != old["manifest"]:
        raise ValueError("Versões, ambiente ou entradas divergentes")
    job = start(m)
    for _ in old["events"]:
        tick(job)
    if digest(encode(job)) != old["sha256"]:
        raise ValueError("Replay divergente")
    log(store, uid, "replay", begin, 0, len(job["events"]))
    return old


def compare(a, b):
    if not (a["completed"] and b["completed"]):
        raise ValueError("Aguardando conclusão")
    ma, mb = a["manifest"], b["manifest"]
    pa, pb = ma["protocol"], mb["protocol"]
    if pa["model_id"] != pb["model_id"] or any(
        ma[k] != mb[k] for k in ("engine_version", "dataset_hashes", "code", "environment_lock")
    ):
        raise ValueError("Compare configurações da mesma família, versão e ambiente")

    def delta(k):
        x, y = [job["analysis"]["contrasts"][k]["mean"] for job in (a, b)]
        return y - x if None not in (x, y) else None

    return {
        "changes": {k: [pa[k], pb[k]] for k in pa if pa[k] != pb[k]},
        "difference": {k: delta(k) for k in a["analysis"]["contrasts"]},
    }


def history(store=DEFAULT):
    entries = []
    for path in sorted(Path(store).glob("*.json"), key=lambda p: -p.stat().st_mtime):
        job = read(path.stem, store)
        entries.append(
            dict(
                id=path.stem,
                protocol=job["manifest"]["protocol"],
                completed=job["completed"],
                time=job["events"][-1]["time"],
                utc=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            )
        )
    return entries


def package(uid, store=DEFAULT):
    job = replay(uid, store)
    m = job["manifest"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("protocol.json", encode(m["protocol"]))
        z.writestr("manifest.json", encode(m))
        z.writestr(f"resultados/lab/runs/{uid}.json", encode(job))
        z.writestr(
            "LEIA-ME.txt",
            "Extraia na raiz de uma cópia da base "
            + m["base"]
            + " em ambiente compatível. Execute python -m retina_lab replay "
            + uid,
        )
        for name in [
            *m["code"],
            "manifests/lab/inputs.json",
            *[f"protocols/lab/{k}.json" for k in "ABC"],
        ]:
            z.write(ROOT / name, name)
    return buf.getvalue()
