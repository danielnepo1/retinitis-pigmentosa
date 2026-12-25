"""Catálogo agregado, com verificação de conteúdo e recálculo independente."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from . import DATA, VERSION, ROOT, BASE
from .validation import check, digest

KEYS = ("oct", "oct_auto", "rho", "energy", "erg", "tissue", "progression")
FULL_SCAN_SHA = "5d817c4acac3120385a55b875ced8e29fb3403f2010eac132f1ba58fba617b44"


@dataclass(frozen=True)
class Sources:
    oct_zip: Path | None = None
    originals: Path | None = None
    erg_file: Path | None = None

    def available(self, key):
        if key == "oct":
            return bool(self.oct_zip)
        if key == "oct_auto":
            return bool(self.oct_zip and self.originals)
        if key == "erg":
            return bool(self.erg_file)
        return key in KEYS


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_index():
    from retina_lab.core.identity import environment
    import scipy
    import numpy
    import PIL

    return dict(
        version=VERSION,
        base=BASE,
        environment=dict(
            **environment(), numpy=numpy.__version__, scipy=scipy.__version__, Pillow=PIL.__version__
        ),
        reports={key: digest(json.loads((DATA / f"{key}.json").read_bytes())) for key in KEYS},
        files={
            str(p.relative_to(ROOT)): file_hash(p)
            for p in sorted(
                list((ROOT / "retina_matrix").glob("*.py"))
                + list((ROOT / "retina_matrix/bench").glob("*.py"))
                + list((ROOT / "retina_matrix/scientist").glob("*.py"))
                + list((DATA / "studies").rglob("*.json"))
                + list((DATA / "studies").rglob("*.md"))
                + [ROOT / "retina_lab" / p for p in (
                    "core/identity.py", "biology/state.py", "adapters/energia.py"
                )]
                + list((ROOT / "retina_matrix/web").glob("*"))
                + list((ROOT / "retina_origins").glob("*.py"))
                + list((ROOT / "manifests/origins").glob("*.json"))
                + list((ROOT / "manifests/origins").glob("*.csv"))
                + [ROOT / "docs/origins" / name for name in (
                    "PERGUNTAS.md", "MAPA_CAUSAL.md", "PROTOCOLOS.md", "RELATORIO_CIENTIFICO.md",
                    "CONES_TRANSICAO.md", "ESTRUTURA.md", "FONTES_COMPLEMENTARES.md", "REPRODUZIR.md",
                )]
                + [
                    DATA / "energy_traces.json",
                    DATA / "energy_supplement.json",
                    ROOT / "scripts/fase4/rush_contract.py",
                    ROOT / "scripts/fase5_ext/liso_epr.py",
                    ROOT / "retina_matrix/requirements.txt",
                ]
            )
            if p.is_file()
        },
        full_scan_sha256=FULL_SCAN_SHA,
    )


def index():
    data = json.loads((DATA / "release.json").read_bytes())
    check(
        data["version"] == VERSION
        and data["full_scan_sha256"] == FULL_SCAN_SHA
        and set(data["reports"]) == set(KEYS),
        "Versão de dados divergente.",
    )
    return data


def published(key):
    check(key in KEYS, "Ensaio desconhecido.")
    value = json.loads((DATA / f"{key}.json").read_bytes())
    check(digest(value) == index()["reports"][key], "Relatório alterado.")
    return value


def integrity():
    data = index()
    check(
        data["base"] == BASE and set(data["files"]) == set(make_index()["files"]),
        "Inventário incompleto.",
    )
    for relative, expected in data["files"].items():
        path = (ROOT / relative).resolve()
        check(
            path.is_relative_to(ROOT) and file_hash(path) == expected, "Arquivo divergente: " + relative
        )
    for k in KEYS:
        published(k)
    return data


def compute(key, paths):
    check(paths.available(key), "Fonte externa ausente. Consulte o guia de reprodução.")
    if key == "oct":
        from .oct import evaluate

        return evaluate(paths.oct_zip)
    if key == "oct_auto":
        from .automatic import evaluate

        return evaluate(paths.oct_zip, paths.originals)
    if key == "rho":
        from .rho import run

        return run()
    if key == "energy":
        from .energy import report

        return report()
    if key == "tissue":
        from .tissue import report

        return report()
    if key == "progression":
        from .progression import report

        return report()
    if key == "erg":
        from .erg import report

        return report(paths.erg_file)
    raise ValueError("Ensaio desconhecido.")


def reproduce(key, sources):
    expected = integrity()["reports"][key]
    actual = digest(compute(key, sources))
    check(actual == expected, "Recálculo divergente. Conferir edição e versões das dependências.")
    return dict(key=key, status="PASS", sha256=actual)


class Scans:
    """Imagens restritas ao exame visual local. Jamais entram no ajuste do corte oculto."""

    def __init__(self, sources):
        self.images = {}
        self.volumes = []
        self.sources = sources
        if not sources.oct_zip:
            check(not sources.originals, "Informe também --oct-zip.")
            return
        from . import oct

        with oct._source(sources.oct_zip) as z:
            mapping = oct._index(z)
        self.volumes = list(mapping)
        if not sources.originals:
            return
        from .automatic import ORIGINAL

        root = Path(sources.originals).resolve()
        combined = hashlib.sha256()
        for code, names in mapping.items():
            for i, rel in enumerate(names):
                path = (root / ORIGINAL / (rel[:-4] + ".TIFF")).resolve()
                check(path.is_relative_to(root) and path.is_file(), "TIFF ausente ou fora do acervo.")
                sha = hashlib.sha256(path.read_bytes()).digest()
                combined.update(sha)
                self.images[code, i] = (path, sha)
        check(combined.hexdigest() == FULL_SCAN_SHA, "Coleção Rasti divergente.")

    def frame(self, code, i):
        from io import BytesIO
        from PIL import Image

        check((code, i) in self.images, "Corte não disponível.")
        path, sha = self.images[code, i]
        raw = path.read_bytes()
        check(hashlib.sha256(raw).digest() == sha, "Imagem divergente.")
        out = BytesIO()
        with Image.open(BytesIO(raw)) as frame:
            resized = frame.convert("L").resize((512, 512), Image.Resampling.BILINEAR)
            resized.info.clear()
            resized.save(out, format="PNG")
        return out.getvalue()

    def view(self, code, mode="manual"):
        check(code in self.volumes, "Volume indisponível.")
        if mode in ("auto", "paired"):
            from .automatic import outer_view

            check(bool(self.images), "Faltam os TIFFs.")
            return outer_view(
                self.sources.oct_zip, self.sources.originals, code, paired=mode == "paired"
            )
        from .oct import outer_view

        return outer_view(self.sources.oct_zip, code)
