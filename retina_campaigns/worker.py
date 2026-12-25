"""Um executor por pasta. Persistir a pergunta antes de solicitar qualquer medida."""

import fcntl
import os
import resource
import shutil
import sqlite3
import time
from contextlib import contextmanager

from retina_lab.core import scheduler
from retina_lab.core.identity import encode
from .design import fingerprint, next_design, observed, protocol, keys, MODELS
from .research import finish
from .store import identity, FINAL


def clock():
    total = 0.0
    for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN):
        usage = resource.getrusage(who)
        total += usage.ru_utime + usage.ru_stime
    return total


@contextmanager
def memory(limit):
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    try:
        target = limit << 20
        if soft != resource.RLIM_INFINITY:
            target = min(soft, target)
        resource.setrlimit(resource.RLIMIT_AS, (target, hard))
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_AS, (soft, hard))


def stop_reason(d):
    p = d["plan"]
    if d["count"] >= p["limit"]:
        return "Limite de simulações atingido."
    width = sum(len(MODELS[k]) for k in keys(p["mission"]))
    if d["count"] >= width * 7 and d["count"] % width == 0:
        recent = [r["test"] for r in d["trials"][-width * 3 :]]
        if all(t and t["decision"] == "Indistinguíveis" for t in recent):
            return "Três rodadas sem separar as previsões pela margem sintética."
    return ""


def end(store, uid, state, reason, charge=(0, 0)):
    with store.session(True) as db:
        row = db.execute("SELECT state FROM campaigns WHERE id=?", (uid,)).fetchone()
        if row and row[0] not in FINAL:
            db.execute("UPDATE campaigns SET state=?,reason=? WHERE id=?", (state, reason, uid))
            db.execute("UPDATE campaigns SET cpu=cpu+?,bytes=bytes+? WHERE id=?", (*charge, uid))
            store.event(db, uid, state, reason)


def work(store, uid):
    d = store.get(uid)
    p = d["plan"]
    if d["state"] not in ("running", "queued"):
        return
    if identity(p) != d["identity"]:
        raise ValueError("Motor, fontes ou ambiente mudaram. Retomada bloqueada.")
    reason = stop_reason(d)
    design = None if reason else next_design(p, d["trials"])
    if not reason and not design:
        reason = "Espaço de desenhos esgotado."
    if d["planned"] and design != d["planned"]:
        raise ValueError("Divergência no desenho pendente.")
    # Reserva conservadora de espaço para o checkpoint, sua substituição e o relatório.
    estimate = (160 * 1024 + p["replicas"] * 28000) if design else 256 * 1024
    if d["cpu"] >= p["cpu"] or d["bytes"] + estimate > p["disk_mb"] * 1024**2:
        return end(store, uid, "exhausted", "Reserva de CPU ou armazenamento esgotada.")
    if shutil.disk_usage(store.path).free < estimate + 8 * 1024**2:
        return end(store, uid, "exhausted", "Espaço livre insuficiente.")
    with store.session(True) as db:
        if db.execute("SELECT state FROM campaigns WHERE id=?", (uid,)).fetchone()[0] not in (
            "queued",
            "running",
        ):
            return
        db.execute(
            "UPDATE campaigns SET state='running',planned=? WHERE id=?",
            (encode(design) if design else None, uid),
        )
        if design and not d["planned"]:
            store.event(
                db,
                uid,
                "design",
                f"{design['key']} · {design['mechanism']} · {design['strength']:g} · {design['reason']}",
            )
    start = clock()
    with memory(p["memory_mb"]):
        if design:
            plan = protocol(p, design)
            path = store.path / "checkpoints"
            run_id = scheduler.freeze(plan)["id"]
            if d["parent"] and scheduler.location(run_id, path).exists():
                job = scheduler.replay(run_id, path)
            else:
                job = scheduler.run(plan, path)
            if not job["completed"]:
                raise ValueError("Checkpoint parcial na reprodução.")
            payload = observed(job, design)
            size = len(encode(job)) + len(encode(payload))
        else:
            payload = finish(p, d["trials"], d["approved"])
            size = len(encode(payload))
    used = clock() - start
    if used + d["cpu"] > p["cpu"] or size + d["bytes"] > p["disk_mb"] * 1024**2:
        return end(
            store, uid, "exhausted", "Orçamento esgotado durante a última operação.", (used, size)
        )
    with store.session(True) as db:
        live = store.get(uid, db)
        if live["state"] in FINAL or (not design and live["state"] == "paused"):
            # Uma pausa ao fechar a campanha vale antes de publicar o parecer.
            db.execute(
                "UPDATE campaigns SET cpu=cpu+?, bytes=bytes+? WHERE id=?",
                (used, size if design else 0, uid),
            )
            return
        if live["chain"] != d["chain"]:
            raise ValueError("Histórico concorrente.")
        db.execute(
            "UPDATE campaigns SET cpu=cpu+?, bytes=bytes+?, planned=NULL WHERE id=?", (used, size, uid)
        )
        checksum = fingerprint([d["chain"], payload])
        if design:
            db.execute(
                "INSERT INTO trials VALUES(?,?,?,?)", (uid, d["count"], encode(payload), checksum)
            )
            db.execute("UPDATE campaigns SET count=count+1 WHERE id=?", (uid,))
            store.event(db, uid, "measured", payload["analysis"]["decision"])
        else:
            if d["parent"] and store.get(d["parent"], db)["checksum"] != checksum:
                raise ValueError("Reprodução divergente da campanha original.")
            db.execute(
                "UPDATE campaigns SET report=?,checksum=?,state='done',reason=? WHERE id=?",
                (encode(payload), checksum, reason, uid),
            )
            store.event(db, uid, "done", reason)


def step(store):
    with (store.path / "worker.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        with store.session(True) as db:
            db.execute("INSERT OR REPLACE INTO heartbeat VALUES(1,?,?)", (time.time(), os.getpid()))
            store.advance(db)
            row = db.execute("""SELECT id FROM campaigns WHERE state IN ('running','queued')
                              ORDER BY state='running' DESC,created LIMIT 1""").fetchone()
        if not row:
            return False
        try:
            work(store, row[0])
        except ValueError as e:
            end(store, row[0], "blocked", str(e))
        except (
            MemoryError,
            ArithmeticError,
            OSError,
            RuntimeError,
            KeyError,
            TypeError,
            sqlite3.Error,
        ) as e:
            end(store, row[0], "failed", f"{type(e).__name__}: {str(e)[:240]}")
        return True


def loop(store, once=False, parent=None):
    while parent is None or os.getppid() == parent:
        if not step(store):
            if once:
                return
            time.sleep(0.75)
