"""Encerrar o executor de uma base temporária e conferir a retomada em outro processo."""

import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]


def restart():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        command = [sys.executable, "-m", "retina_campaigns", "--home", tmp]

        def cli(*args):
            return subprocess.check_output(command + list(args), cwd=ROOT, timeout=120)

        uid = json.loads(cli("create", "B"))["id"]
        with subprocess.Popen(command + ["worker"], cwd=ROOT) as worker:
            try:
                with sqlite3.connect(folder / "campaigns.db") as db:
                    deadline = time.monotonic() + 40
                    while time.monotonic() < deadline:
                        count = db.execute("SELECT count FROM campaigns WHERE id=?", (uid,)).fetchone()[
                            0
                        ]
                        if count >= 3:
                            break
                        time.sleep(0.01)
                assert 3 <= count < 30
            finally:
                worker.kill()
                worker.wait(timeout=5)
        cli("worker", "--once")
        trial = json.loads(cli("show", uid))
        assert trial["state"] == "done" and trial["count"] == 30
        assert [r["action"] for r in trial["events"]].count("design") == 30
        assert [r["action"] for r in trial["events"]].count("measured") == 30
        cli("export", uid, str(folder / "run.zip"))
        fresh = json.loads(cli("verify", str(folder / "run.zip")))
        assert fresh["status"] == "PASS" and fresh["checksum"] == trial["checksum"]
        print("PASS · SIGKILL após", count, "ensaios ·", fresh["checksum"])


if __name__ == "__main__":
    restart()
