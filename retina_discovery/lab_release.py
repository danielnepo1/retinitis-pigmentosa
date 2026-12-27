"""Run the unmodified Lab verifier, then compare both releases in the same runtime."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from retina_lab import ROOT
from retina_lab.core.identity import digest, encode, hashes

VERIFIERS = ("retina_lab/verify.py", "retina_english/audit.py")
INVENTORY = "manifests/lab/release.json"


def trajectories():
    """Replay each native identity before comparing all non-identity content."""
    from retina_lab.core.experiment import template
    from retina_lab.core.scheduler import replay, run
    from retina_lab.evidence.registry import analyze

    result = {}
    with TemporaryDirectory() as store:
        for key in "ABC":
            job = run(template(key), store)
            replay(job["manifest"]["id"], store)
            # A verifier change alters exactly these three fields. Never write
            # this comparison view as a manifest or substitute it for a run.
            del job["sha256"], job["manifest"]["id"], job["manifest"]["code"][VERIFIERS[0]]
            result[key] = digest(encode([job, analyze(key)]))
    return result


def historical_copy(root, pinned):
    """Materialize only the original inventory. Verify every byte before import."""
    for name, expected in pinned.items():
        source = ROOT / name
        if name in VERIFIERS:
            source = ROOT / "manifests/discovery/base" / (source.name + ".txt")
        raw = source.read_bytes()
        if digest(raw) != expected:
            raise ValueError(f"Changed historical Lab file {name}")
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    (root / INVENTORY).write_bytes((ROOT / INVENTORY).read_bytes())


def verify():
    from .revision import updates

    current = updates()
    pinned = json.loads((ROOT / INVENTORY).read_bytes())
    expected = pinned | {name: current[name] for name in (*VERIFIERS, "retina_discovery/lab_release.py")}
    if hashes(expected) != expected:
        raise ValueError("Changed Lab distribution")
    with TemporaryDirectory() as directory:
        root = Path(directory)
        historical_copy(root, pinned)
        # This helper is outside retina_lab so neither code identity includes it.
        (root / "compare_lab.py").write_bytes(Path(__file__).read_bytes())
        child = subprocess.run([sys.executable, "-E", "-s", "-B", "-m", "compare_lab"],
                               cwd=root, capture_output=True, text=True)
        if child.returncode:
            raise ValueError("Historical Lab verification failed: " + child.stderr.strip())
        status, content = child.stdout.splitlines()
        if json.loads(content) != trajectories():
            raise ValueError("Lab trajectories or reanalysis differ between releases")
        print("Historical Lab ·", status)
        print("Current Lab · PASS · identical trajectories and reanalyses · distinct code IDs")


if __name__ == "__main__" and Path(__file__).name == "compare_lab.py":
    from retina_lab.verify import main

    main()
    print(json.dumps(trajectories(), sort_keys=True))
