"""Identity by addressable content and randomness flows."""

import hashlib
import json
import platform
import random
import sys

from retina_lab import ROOT, VERSION

BASE = "ccc61e0bb7a6009564d788b64571cff892784b5e"


def encode(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stream(seed, experiment, *address):
    return random.Random(int(digest(encode([seed, experiment, *address])), 16))


def hashes(paths, root=ROOT):
    return {str(p): digest((root / p).read_bytes()) for p in sorted(set(map(str, paths)))}


def environment():
    return dict(
        python=sys.version.split()[0],
        implementation=platform.python_implementation(),
        system=platform.system(),
        arch=platform.machine(),
        libc=platform.libc_ver()[0],
        libc_version=platform.libc_ver()[1],
        rng="MT19937 / SHA256 address",
    )


def source_hashes():
    return hashes(p.relative_to(ROOT) for p in (ROOT / "retina_lab").rglob("*.py"))


LOADED = source_hashes()


def require_current_source():
    if source_hashes() != LOADED:
        raise ValueError('Code changed. Restart engine to use new version.')


def manifest(protocol, inputs):
    require_current_source()
    from retina_english import source
    payload = dict(
        engine_version=VERSION,
        protocol=protocol,
        base=BASE,
        code=LOADED.copy(),
        environment_lock=environment(),
        dataset_hashes=hashes(inputs, source()),
    )
    return {"id": digest(encode(payload)), **payload}
