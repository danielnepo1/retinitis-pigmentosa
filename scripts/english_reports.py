"""Render or verify readable English copies. Never write to the signed input directories."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from retina_english import english


def render(check=True):
    data = ROOT / "manifests/matrix"
    keys = json.loads((data / "release.json").read_bytes())["reports"]
    files = sorted((ROOT / "protocols/lab").glob("*.json")) + [data / f"{key}.json" for key in keys]
    for item in files:
        target = ROOT / "reports" / item.parent.name / item.name
        obj = english(json.loads(item.read_bytes()), schema=True)
        payload = (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
        if check:
            if target.read_bytes() != payload:
                raise ValueError(f"Reading copy mismatch for {item.name}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh the English reading copies")
    render(check=not parser.parse_args().write)
