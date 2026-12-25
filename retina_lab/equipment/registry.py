"""Contratos de observação. Todos os limites numéricos do simulador são sintéticos."""

from dataclasses import asdict, dataclass
from math import isfinite


@dataclass(frozen=True)
class Instrument:
    id: str
    station: str
    name: str
    observable: str
    status: str
    source: str
    unit: str = ""
    resolution: float | None = None
    dynamic_range: tuple | None = None
    lod: float | None = None
    uncertainty: float | None = None
    capacity: int | None = None
    duration: int = 0

    def capabilities(self):
        return dict(asdict(self), operational=self.status != "BLOQUEADO")

    def validate_setup(self, observable, unit, count):
        if self.status == "BLOQUEADO":
            raise ValueError(self.source)
        if observable != self.observable or unit != self.unit or not 0 < count <= self.capacity:
            raise ValueError("Observável, unidade ou capacidade incompatível")

    def calibrate(self, blank=0.0, standard=1.0):
        if self.status != "SINTÉTICO" or not 0 <= blank < standard <= 1:
            raise ValueError("Referências inadequadas para calibração sintética")
        return {"blank": blank, "gain": 1 / (standard - blank)}

    def execute(self, state, rng, calibration, failure=False):
        self.validate_setup(self.observable, self.unit, 1)
        if self.status != "SINTÉTICO":
            raise ValueError("Leitor de arquivo não aceita estado simulado")
        signal = state.get(self.observable)
        if self.id == "nad" and signal is not None:
            signal /= signal + state["H"]
        return self.measure(signal, rng, calibration, failure)

    def measure(self, signal, rng, calibration, failure=False):
        if self.status != "SINTÉTICO":
            raise ValueError("Medição indisponível")
        if failure or signal is None:
            return self.export_result(None, "falha" if failure else "ausente")
        if not isfinite(signal) or not 0 <= signal <= 1:
            raise ValueError("Estado fora do domínio")
        raw = (signal - calibration["blank"]) * calibration["gain"] + rng.uniform(
            -self.uncertainty, self.uncertainty
        )
        qc = self.quality_control(raw)
        value = (
            round(round(raw / self.resolution) * self.resolution, 6) if qc in ("ok", "zero") else None
        )
        return self.export_result(value, qc)

    def quality_control(self, raw):
        if self.status != "SINTÉTICO" or not isfinite(raw):
            raise ValueError("Sinal ou instrumento inválido")
        # Zero: leitura quantizada na resolução coincide com o branco.
        # Abaixo do LD: leitura não nula, inferior ao limite de detecção.
        quantized = round(raw / self.resolution) * self.resolution
        if quantized == 0:
            return "zero"
        if raw < self.lod:
            return "abaixo_ld"
        return "saturado" if raw > self.dynamic_range[1] else "ok"

    def export_result(self, value, qc):
        return dict(
            instrument=self.id,
            observable=self.observable,
            value=value,
            unit=self.unit,
            qc=qc,
            status=self.status,
        )


CATALOG = {}
for code, station, name, variable in [
    ("surface", "Proteínas", "Citometria de superfície", "trafego"),
    ("protein", "Proteínas", "Leitor de abundância", "abundancia"),
    ("signal", "Proteínas", "Repórter de sinalização", "sinal"),
    ("atp", "Metabolismo", "Leitor de ATP", "A"),
    ("nad", "Metabolismo", "Fração NAD+ no pool", "N"),
    ("marker", "Microscopia", "Fluorescência glial", "marcador"),
    ("survival", "Cultura e organoides", "Contagem de sobreviventes", "sobrevivencia"),
]:
    CATALOG[code] = Instrument(
        code,
        station,
        name,
        variable,
        "SINTÉTICO",
        "Contrato v1 · ruído uniforme ±0,01, branco 0 e padrão 1",
        "u.a.",
        0.001,
        (0, 1),
        0.015,
        0.01,
        128,
        1,
    )

for code, station, name, reason in [
    ("culture", "Cultura e organoides", "Incubadora e placas", "Dinâmica de diferenciação calibrada"),
    (
        "prep",
        "Preparação de amostras",
        "Pipetas, centrífuga e armazenamento",
        "Volumes e incerteza de preparação",
    ),
    ("blot", "Proteínas", "Western blot e imunoensaios", "Padrões de abundância"),
    (
        "chen",
        "Proteínas",
        "Chen · Light, Dark e abundância",
        "Dataset S02 final, escalas, filtros e controles",
    ),
    ("confocal", "Microscopia", "Confocal e colocalização", "Imagens com metadados ópticos"),
    (
        "flux",
        "Metabolismo",
        "OCR/ECAR, FLIM e espectrometria",
        "Curvas de referência e restrições de fluxo",
    ),
    ("pcr", "Genômica e RNA", "qPCR e sequenciamento", "Eficiência e modelo de lote"),
    ("erg", "Eletrofisiologia", "ERG e registro celular", "Modelo estímulo–resposta independente"),
    (
        "oct",
        "Imagem retiniana",
        "OCT, autofluorescência e segmentação",
        "Imagens autorizadas e validação de segmentação",
    ),
    (
        "fst",
        "Visão funcional",
        "Perimetria, FST e tarefas",
        "Desfechos pareados e calibração por tarefa",
    ),
    (
        "compute",
        "Computação científica",
        "Núcleos, armazenamento e filas",
        "Reserva física de memória, prioridade e escalonador distribuído",
    ),
]:
    CATALOG[code] = Instrument(code, station, name, "—", "BLOQUEADO", reason)
