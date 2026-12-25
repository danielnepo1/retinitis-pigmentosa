"""English views over the immutable research record."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive/pt-9dd0de9.zip"
PIN = "680a43c2347b7fbc01e689a7db995c2a2665c827235830bf7911d23fbff4fcfd"


def extract(folder):
    """Only unpack a checked, project-owned snapshot, never an uploaded ZIP."""
    import io
    payload = ARCHIVE.read_bytes()
    if sha256(payload).hexdigest() != PIN:
        raise ValueError("Historical edition checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(payload)) as sealed:
        sealed.extractall(folder)


@lru_cache(maxsize=1)
def _snapshot():
    temp = tempfile.TemporaryDirectory(prefix="retina-9dd0de9-")
    extract(temp.name)
    return temp


def source():
    return Path(_snapshot().name)


def historical(*args):
    """Run the original audit in a separate interpreter and working directory."""
    result = subprocess.run([sys.executable, "-E", "-s", "-m", *args],
                            cwd=source(), capture_output=True, text=True)
    if result.returncode:
        raise ValueError("Historical replay failed. Check the edition and environment.")
    return json.loads(result.stdout)


@lru_cache
def catalog(name):
    return json.loads((ROOT / "migration" / (name + ".json")).read_bytes())


def english(value, *, schema=False):
    """Translate authored labels. Never infer values from unknown user input."""
    if isinstance(value, (list, tuple)):
        return [english(x, schema=schema) for x in value]
    if isinstance(value, dict):
        fields = catalog("fields") if schema else {}
        out = {}
        for k, v in value.items():
            key = fields.get(k, k)
            if key in out:
                raise ValueError("Ambiguous English field name")
            out[key] = v if k in ("id", "uid", "sha256", "pmid", "doi", "url", "seed", "previous") else english(v, schema=schema)
        return out
    if isinstance(value, str):
        if schema:
            value = catalog("codes").get(value, value)
        return catalog("labels").get(value, value)
    return value
