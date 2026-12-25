"""Persistent registration, a single transaction by decision and result."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import sqlite3
import time
import uuid

from retina_lab import ROOT
from retina_lab.core.identity import encode, environment, hashes, require_current_source
from retina_lab.evidence.registry import check_inputs
from . import VERSION, BASE
from .design import fingerprint, settings, keys

HOME = Path(os.environ.get("RETINA_HOME", ROOT / "retina_campaigns/runtime")).resolve()
FINAL = ("done", "exhausted", "cancelled", "failed", "blocked")
SCHEMA = """
CREATE TABLE IF NOT EXISTS campaigns(
 id TEXT PRIMARY KEY, created REAL, state TEXT, plan BLOB, identity BLOB, seal TEXT,
 approved BLOB, planned BLOB, count INTEGER DEFAULT 0, cpu REAL DEFAULT 0, bytes INTEGER DEFAULT 0,
 report BLOB, checksum TEXT, reason TEXT DEFAULT '', parent TEXT);
CREATE TABLE IF NOT EXISTS trials(campaign TEXT, ordinal INTEGER, payload BLOB,
 checksum TEXT, PRIMARY KEY(campaign,ordinal));
CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, campaign TEXT, at REAL,
 action TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS reviews(campaign TEXT, proposal TEXT, stage TEXT,
 actor TEXT, note TEXT, at REAL, PRIMARY KEY(campaign,proposal,stage));
CREATE TABLE IF NOT EXISTS cadence(
 campaign TEXT PRIMARY KEY, series TEXT, cycle INTEGER, total INTEGER, hours INTEGER,
 previous TEXT, UNIQUE(series,cycle));
CREATE INDEX IF NOT EXISTS next_cycle ON cadence(previous);
CREATE TABLE IF NOT EXISTS heartbeat(id INTEGER PRIMARY KEY, at REAL, pid INTEGER);
"""


def code_hashes():
    return hashes(p.relative_to(ROOT) for p in ROOT.glob("retina_campaigns/*.py"))


LOADED = code_hashes()


def identity(p):
    require_current_source()
    if LOADED != code_hashes():
        raise ValueError('Code updated. Restart service.')
    sources = {}
    from .evidence import PINNED, ROOT as inputs_root

    if hashes(PINNED, inputs_root) != PINNED:
        raise ValueError("Library or evidence altered.")
    sources.update(PINNED)
    for k in keys(p["mission"]):
        sources.update(check_inputs(k))
    return dict(
        base=BASE,
        version=VERSION,
        environment=environment(),
        code=LOADED.copy(),
        inputs=sources,
        engine=hashes(f.relative_to(ROOT) for f in ROOT.glob("retina_lab/**/*.py")),
    )


class Store:
    def __init__(self, path=HOME):
        self.path = Path(path)
        self.path.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = self.path / "campaigns.db"
        with self.session() as conn:
            conn.commit()
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(SCHEMA)

    @contextmanager
    def session(self, write=False):
        conn = sqlite3.connect(self.db, timeout=12)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield conn
        finally:
            conn.close()

    @staticmethod
    def event(conn, uid, action, note=""):
        conn.execute(
            "INSERT INTO events(campaign,at,action,note) VALUES(?,?,?,?)",
            (uid, time.time(), action, note),
        )

    def create(self, plan, parent=None, *, cycles=1, hours=0):
        """Freeze an entire series in one transaction. Only one cycle is eligible at a time."""
        if (
            type(cycles) is not int
            or not 1 <= cycles <= 30
            or type(hours) is not int
            or not 0 <= hours <= 168
        ):
            raise ValueError("Use 1 to 30 campaigns and range from 0 to 168 hours.")
        if (cycles == 1 and hours != 0) or (parent and cycles != 1):
            raise ValueError("The applicant shall be informed of the reasons for the request.")
        p = settings(plan)
        if p["seed"] + cycles - 1 > 2147483647:
            raise ValueError("Early seed too high for the series.")
        snapshot = identity(p)
        uid = uuid.uuid4().hex
        with self.session(True) as db:
            if parent:
                prev = self.get(parent, db)
                if prev["identity"] != snapshot or prev["plan"] != p or not prev["report"]:
                    raise ValueError("Uncompatible version or plan for reproduction.")
                approved = prev["approved"]
            else:
                approved = []
                versions = {p["mission"]: snapshot}
                for decision in db.execute("SELECT * FROM reviews WHERE stage='approved' ORDER BY at"):
                    prior = self.get(decision["campaign"], db)
                    line = prior["plan"]["mission"]
                    if line not in versions:
                        versions[line] = identity(prior["plan"])
                    if prior["identity"] != versions[line]:
                        continue
                    selected = decision["proposal"]
                    review = next(
                        (
                            r
                            for r in prior["reviews"]
                            if r["proposal"] == selected and r["stage"] == "technical"
                        ),
                        None,
                    )
                    if not review or review["actor"].casefold() == decision["actor"].casefold():
                        raise ValueError("Independent review absent.")
                    m = next(
                        (m for m in prior["report"]["proposals"] if m["proposal"] == selected), None
                    )
                    if not m or m["status"] != "EXPLORATÓRIO" or m["blocked"]:
                        raise ValueError("Approved divergent candidate.")
                    if m["line"] in keys(p["mission"]) and m not in approved:
                        approved.append(m)
                if len(approved) > 100:
                    raise ValueError("Limit of active comparators exceeded.")
            previous = None
            for i in range(cycles):
                key = uid if i == 0 else uuid.uuid4().hex
                current = {**p, "seed": p["seed"] + i}
                seal = fingerprint([current, snapshot, approved])
                state = "scheduled" if previous else "queued"
                db.execute(
                    """INSERT INTO campaigns(id,created,state,plan,identity,seal,approved,parent)
                 VALUES(?,?,?,?,?,?,?,?)""",
                    (
                        key,
                        time.time(),
                        state,
                        encode(current),
                        encode(snapshot),
                        seal,
                        encode(approved),
                        parent,
                    ),
                )
                self.event(db, key, state, "Plano congelado · " + seal[:12])
                if cycles > 1:
                    db.execute(
                        "INSERT INTO cadence VALUES(?,?,?,?,?,?)",
                        (key, uid, i + 1, cycles, hours, previous),
                    )
                    self.event(
                        db,
                        key,
                        "cycle",
                        f"Série {uid} · ciclo {i + 1}/{cycles} · {hours} h após a conclusão anterior.",
                    )
                previous = key
        return uid

    def get(self, uid, db=None):
        if db is None:
            with self.session() as db:
                return self.get(uid, db)
        row = db.execute("SELECT * FROM campaigns WHERE id=?", (uid,)).fetchone()
        if not row:
            raise ValueError("Missing campaign.")
        d = dict(row)
        cadence = db.execute("SELECT * FROM cadence WHERE campaign=?", (uid,)).fetchone()
        d["cadence"] = dict(cadence) if cadence else None
        for k in ("plan", "identity", "approved", "planned", "report"):
            if d[k] is not None:
                d[k] = json.loads(d[k])
        chain = fingerprint([d["plan"], d["identity"], d["approved"]])
        if chain != d["seal"]:
            raise ValueError("- Corrupt plan.")
        d["trials"] = []
        for i, r in enumerate(
            db.execute("SELECT * FROM trials WHERE campaign=? ORDER BY ordinal", (uid,))
        ):
            t = json.loads(r["payload"])
            chain = fingerprint([chain, t])
            if r["ordinal"] != i or chain != r["checksum"]:
                raise ValueError("Divergence in scientific history.")
            d["trials"].append(t)
        if d["count"] != len(d["trials"]):
            raise ValueError("History incomplete.")
        if (d["state"] == "done") != (d["report"] is not None and d["checksum"] is not None):
            raise ValueError("State and report divergent.")
        if d["report"] is not None and fingerprint([chain, d["report"]]) != d["checksum"]:
            raise ValueError("Report corrupted.")
        d["chain"] = chain
        for key in ("events", "reviews"):
            d[key] = [
                dict(r)
                for r in db.execute("SELECT * FROM " + key + " WHERE campaign=? ORDER BY rowid", (uid,))
            ]
        return d

    def listing(self):
        with self.session() as db:
            result = []
            for row in db.execute("""SELECT id,created,state,plan,count,cpu,bytes,checksum,reason,parent
                                    ,series,cycle,total,hours FROM campaigns LEFT JOIN cadence ON campaign=id
                                    ORDER BY created DESC"""):
                result.append(dict(dict(row), plan=json.loads(row["plan"])))
            return result

    @staticmethod
    def advance(db):
        # The wall clock schedules the next campaign, never virtual time.
        waiting = db.execute("""SELECT cadence.campaign,previous,hours,prev.state,cadence.series
          FROM cadence JOIN campaigns prev ON prev.id=previous JOIN campaigns c ON c.id=cadence.campaign
          WHERE c.state='scheduled' AND prev.state IN ('done','cancelled','exhausted','failed','blocked')
          ORDER BY cycle""").fetchall()
        for row in waiting:
            key = row["campaign"]
            if row["state"] != "done":
                targets = db.execute(
                    """SELECT campaign FROM cadence JOIN campaigns ON campaign=id
                            WHERE series=? AND state='scheduled'""",
                    (row["series"],),
                ).fetchall()
                for (target,) in targets:
                    db.execute(
                        "UPDATE campaigns SET state='blocked',reason=? WHERE id=?",
                        ("Ciclo anterior não concluído.", target),
                    )
                    Store.event(db, target, "blocked", "Série interrompida pelo ciclo anterior.")
                continue
            last = db.execute(
                "SELECT MAX(at) FROM events WHERE campaign=? AND action='done'", (row["previous"],)
            ).fetchone()[0]
            if last is not None and time.time() >= last + 3600 * row["hours"]:
                db.execute("UPDATE campaigns SET state='queued' WHERE id=?", (key,))
                Store.event(db, key, "queued", "Intervalo da série concluído.")

    def cancel_series(self, uid):
        with self.session(True) as db:
            targets = db.execute(
                """SELECT campaign FROM cadence JOIN campaigns ON campaign=id
                WHERE series=? AND state IN ('scheduled','queued','running','paused')""",
                (uid,),
            ).fetchall()
            if not targets:
                raise ValueError("Unknown or terminated series.")
            for row in targets:
                db.execute("UPDATE campaigns SET state='cancelled' WHERE id=?", (row[0],))
                self.event(db, row[0], "cancelled", "Cancelamento da série.")
        return len(targets)

    def heartbeat(self):
        with self.session() as db:
            row = db.execute("SELECT * FROM heartbeat WHERE id=1").fetchone()
        return dict(row) if row else None

    def command(self, uid, action):
        states = {
            "pause": (("queued", "running"), "paused"),
            "resume": (("paused",), "queued"),
            "cancel": (("queued", "running", "paused"), "cancelled"),
        }
        if action not in states:
            raise ValueError("Unknown action.")
        with self.session(True) as db:
            old = self.get(uid, db)
            valid, state = states[action]
            if old["state"] not in valid:
                raise ValueError("Action incompatible with the current stage.")
            db.execute("UPDATE campaigns SET state=? WHERE id=?", (state, uid))
            self.event(db, uid, state)

    def review(self, uid, proposal, stage, actor, note):
        if stage not in ("technical", "approved", "rejected") or not all(
            isinstance(s, str) and 2 <= len(s.strip()) <= 800 for s in (actor, note)
        ):
            raise ValueError("Register responsible and justified.")
        with self.session(True) as db:
            d = self.get(uid, db)
            model = next(
                (m for m in (d["report"] or {}).get("proposals", []) if m["proposal"] == proposal), None
            )
            if not model:
                raise ValueError("Unknown candidate.")
            if stage != "rejected" and d["identity"] != identity(d["plan"]):
                raise ValueError("Review requires the original environment.")
            prior = [r for r in d["reviews"] if r["proposal"] == proposal]
            if any(r["stage"] in ("approved", "rejected", stage) for r in prior):
                raise ValueError("Decision already registered.")
            if stage != "rejected" and (model["status"] != "EXPLORATÓRIO" or model.get("blocked")):
                raise ValueError("Ineligible model for adoption.")
            if stage == "approved" and (
                not prior or actor.strip().casefold() == prior[0]["actor"].casefold()
            ):
                raise ValueError("It requires a different prior and responsible technical opinion.")
            db.execute(
                "INSERT INTO reviews VALUES(?,?,?,?,?,?)",
                (uid, proposal, stage, actor.strip(), note.strip(), time.time()),
            )
            self.event(db, uid, stage, proposal[:12] + " · " + actor.strip())

    def backup(self, target):
        with Path(target).open("xb"):
            pass
        dest = sqlite3.connect(target)
        try:
            with self.session() as db:
                db.backup(dest)
        finally:
            dest.close()
