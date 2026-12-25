"""Leitores de observações já publicadas. Não geram novas medidas simuladas."""

import csv
import io
import math
from collections import Counter
from hashlib import sha256

from retina_lab import ROOT
from .registry import CATALOG, Instrument

# Cópias das referências em manifests/{fase4,fase5_ext,fase5}/integridade.csv.
# Não recalcular estes valores a partir da própria entrada durante uma execução.
HASHES = {
    "rous": "098502fba27be0b7857c7814c6d6423178c3757c62244754f3e047ada8b19ad7",
    "ratio": "90129e0d1ef7aa4d6b9fd6cf29f13beec9baac7cf4e56e0ac51f6c592944c44f",
    "rna": "b18b6dade27df901cab9b85cc4dc9b4de458fa463d6e4abd506bc96fa4fd49f9",
}
KEYS = {
    "rous": ("troca",),
    "ratio": ("contraste", "analito"),
    "rna": ("etiologia", "amostra", "dia", "condicao", "anotacao", "classe", "gene"),
}


class Archive(Instrument):
    """Contagens de linhas por controle de qualidade, sem inferir replicação biológica."""

    def calibrate(self, blank=0.0, standard=1.0):
        return {
            "sha256": HASHES[self.id],
            "calibrated": False,
            "note": "Escala original da tabela. Sem ajuste de instrumento ou ruído adicional.",
        }

    def quality_control(self, raw):
        if raw is None:
            return "ausente"
        if not math.isfinite(raw) or (self.id != "rous" and raw < 0):
            raise ValueError("Leitura inválida para a escala do arquivo")
        return "zero" if raw == 0 else "ok"

    def measure(self, row, rng=None, calibration=None, failure=False):
        raw = row[self.observable]
        value = None if raw == "" else float(raw)
        if self.id == "rna" and value is not None:
            reads, size = int(row["contagem"]), int(row["biblioteca"])
            if (
                not 0 <= reads <= size
                or size == 0
                or not math.isclose(value, reads * 1e6 / size, rel_tol=1e-12, abs_tol=1e-12)
            ):
                raise ValueError("CPM incompatível com a contagem e a biblioteca")
        return self.export_result(value, self.quality_control(value))

    def execute(self, state=None, rng=None, calibration=None, failure=False):
        if state is not None or rng is not None or calibration is not None or failure:
            raise ValueError("Leitor de arquivo não aceita estado simulado")
        raw = (ROOT / self.source).read_bytes()
        digest = sha256(raw).hexdigest()
        if digest != self.calibrate()["sha256"]:
            raise ValueError(f"SHA-256 divergente em {self.source}")
        seen = set()
        counts = Counter()
        for row in csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")):
            key = tuple(row[k] for k in KEYS[self.id])
            if not all(key) or key in seen:
                raise ValueError("Chave ausente ou repetida no arquivo")
            seen.add(key)
            counts[self.measure(row)["qc"]] += 1
        self.validate_setup(self.observable, self.unit, len(seen))
        return dict(
            instrument=self.id,
            observable=self.observable,
            status=self.status,
            unit=self.unit,
            source=self.source,
            sha256=digest,
            records=len(seen),
            observed=counts["ok"] + counts["zero"],
            zeros=counts["zero"],
            missing=counts["ausente"],
            qc="ok",
        )


for key, station, name, field, path, unit, count in [
    (
        "rous",
        "Proteínas",
        "Roushar · superfície de RHO",
        "Roushar_log10",
        "fase4/rho/matriz.csv",
        "log₁₀ de fluorescência",
        6612,
    ),
    (
        "ratio",
        "Metabolismo",
        "Energia · razões por analito",
        "razao",
        "fase5_ext/energia/razoes.csv",
        "razão adimensional",
        40,
    ),
    (
        "rna",
        "Genômica e RNA",
        "Organoides · RNA agregado",
        "cpm",
        "fase5/glia/organoides_pseudobulk.csv",
        "CPM",
        3165,
    ),
]:
    CATALOG[key] = Archive(
        key, station, name, field, "EXPLORATÓRIO", "resultados/" + path, unit, capacity=count
    )
