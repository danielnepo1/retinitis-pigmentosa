"""Immutable events. The custodian retains an external copy of the hashes."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from retina_lab.core.identity import digest, encode, hashes

from .. import DATA, ROOT
from .protocol import SCOPE, identifier, parse, require


def code_hash():
    paths = [
        p.relative_to(ROOT)
        for name in ("bench", "scientist")
        for p in (ROOT / "retina_matrix" / name).glob("*.py")
    ]
    paths += [
        "retina_lab/core/identity.py",
        "retina_lab/biology/state.py",
        "retina_lab/adapters/energy.py",
    ]
    return digest(encode(hashes(paths)))


def folder(root, study_id):
    path = Path(root) / identifier(study_id)
    require(not path.is_symlink(), "Invalid study directory.")
    return path


def write_once(path, raw):
    """Publish atomically without overwriting another process’s output."""
    with NamedTemporaryFile(dir=path.parent) as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
        os.chmod(f.name, 0o444)
        try:
            os.link(f.name, path)
        except FileExistsError:
            require(
                path.is_file() and not path.is_symlink() and path.read_bytes() == raw,
                "Immutable artifact already registered with different content.",
            )


def event(kind, previous, **payload):
    data = dict(**SCOPE, kind=kind, previous=previous, **payload)
    raw = encode(data)
    return parse(raw) | {"sha256": digest(raw)}


def _bytes(data):
    # Indent contracts and evaluations for readability. Keep readings compact.
    if data["kind"] == "run":
        return encode(data) + b"\n"
    return (
        json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    ).encode()


def publish(path, data):
    write_once(path / (data["kind"] + ".json"), _bytes(data))
    return data


# Only the published archive may carry this exact historical scope. Keeping it
# separate avoids altering the hashes or admitting it for new registrations.
_ARCHIVE_SCOPE = {
    **SCOPE,
    "notice": "Pesquisa computacional · Sem uso clínico",
    "domain": "F1 sintético · Apenas o cenário, a janela e os instrumentos registrados. Sem calibração biológica.",
}


def read(path, kind, previous):
    file = path / (kind + ".json")
    require(not file.is_symlink() and file.is_file(), f"Missing event {kind}.")
    raw = file.read_bytes()
    data = parse(raw)
    scope = SCOPE
    if path.parent.resolve() == (DATA / "studies").resolve():
        scope = _ARCHIVE_SCOPE
    require(
        isinstance(data, dict)
        and data.get("previous") == previous
        and data.get("kind") == kind
        and all(data.get(k) == v for k, v in scope.items())
        and data.get("sha256") == digest(encode({k: v for k, v in data.items() if k != "sha256"}))
        and raw == _bytes(data),
        f"Integrity check failed for {kind}.",
    )
    return data
