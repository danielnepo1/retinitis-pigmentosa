"""Eventos imutáveis por API. O custodiante guarda uma cópia externa dos hashes."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from retina_lab.core.identity import digest, encode, hashes

from .. import ROOT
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
        "retina_lab/adapters/energia.py",
    ]
    return digest(encode(hashes(paths)))


def folder(root, study_id):
    path = Path(root) / identifier(study_id)
    require(not path.is_symlink(), "Diretório de estudo inválido.")
    return path


def write_once(path, raw):
    """Publicar atomicamente sem janela de sobrescrita entre processos."""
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
                "Artefato imutável já registrado com outro conteúdo.",
            )


def event(kind, previous, **payload):
    data = dict(**SCOPE, kind=kind, previous=previous, **payload)
    raw = encode(data)
    return parse(raw) | {"sha256": digest(raw)}


def _bytes(data):
    # JSON legível para o contrato e o parecer. Leituras em representação compacta.
    if data["kind"] == "run":
        return encode(data) + b"\n"
    return (
        json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    ).encode()


def publish(path, data):
    write_once(path / (data["kind"] + ".json"), _bytes(data))
    return data


def read(path, kind, previous):
    file = path / (kind + ".json")
    require(not file.is_symlink() and file.is_file(), f"Falta o evento {kind}.")
    raw = file.read_bytes()
    data = parse(raw)
    require(
        isinstance(data, dict)
        and data.get("previous") == previous
        and data.get("kind") == kind
        and all(data.get(k) == v for k, v in SCOPE.items())
        and data.get("sha256") == digest(encode({k: v for k, v in data.items() if k != "sha256"}))
        and raw == _bytes(data),
        f"Integridade comprometida em {kind}.",
    )
    return data
