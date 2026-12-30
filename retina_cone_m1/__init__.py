"""Protocol M1 for cone identification in degenerating retina. Research use only."""

from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/cone_m1"
LOCK = "b983c9a020492d735b7076a17d2d3756821fc69eba48d204f202ff9cf26fcb9a"  # SHA-256 of protocol.sha256 in the pre-registration commit.


def lock():
    """Refuse to run when any pre-registered file differs from the locked commit."""
    record = (DATA / "protocol.sha256").read_bytes()
    if sha256(record).hexdigest() != LOCK:
        raise ValueError("The lock record of CONE-M1/1 changed.")
    for line in record.decode().splitlines():
        digest, name = line.split("  ")
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Locked file changed: {name}")


PLAN = json.loads((DATA / "protocol.json").read_bytes())
