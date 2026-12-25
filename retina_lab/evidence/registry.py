"""Unchangeable links between questions, sources, controls and limits."""

import csv
import json

from retina_english import source
ROOT = source()
from retina_lab.adapters import energy, glia, rho
from retina_lab.core.identity import hashes, require_current_source
from retina_lab.equipment.archive import CATALOG

ADAPTERS = {"A": rho, "B": energy, "C": glia}
READERS = {"A": "rous", "B": "ratio", "C": "rna"}
INDEX = {
    "atlas": "atlas-mutacional/cobertura.csv",
    "estrutura": "atlas-mutacional/uniprot.csv",
    "hipoteses": "simulacoes/criterios.csv",
    "registro": "docs/fase5/continuidade/ESTADO_FINAL.csv",
    "idua": "resultados/fase5_ext/liso/resumo.csv",
    "recuperacao": "resultados/fase5_ext/clinica/limites.csv",
}
SHARED = [
    *INDEX.values(),
    "docs/fase5/continuidade/FONTES.csv",
    "docs/fase5/continuidade/RESULTADOS_NEGATIVOS.md",
    "docs/fase4/PROTOCOLOS/RUSH2A.md",
    "docs/fase5/PROTOCOLOS/FUNCAO.md",
    "docs/fase5/continuidade/PROTOCOLOS/RNA.md",
    "resultados/fase4/rna/rdh12_duplicatas.csv",
    "simulacoes/METODO.md",
    "docs/fase5/PROTOCOLOS/IDUA.md",
]
LINES = {
    "A": dict(
        title="Tráfego e função de RHO",
        short="Rodopsina",
        hypothesis="O tráfego de RHO antecipa a resposta à luz em diferentes sistemas?",
        support="Há associação em parte do painel dirigido de Scott.",
        against="Nove discordâncias em 23 trocas com tráfego alto. YC-001 não melhorou a previsão externa de superfície.",
        missing="Chen S02 final com escala, filtros, controles e versão. Light primário. OCT-980 requer dados próprios.",
    ),
    "B": dict(
        title="Energia de fotorreceptores",
        short="Metabolismo",
        hypothesis="O estado redox antecipa a disponibilidade de ATP?",
        support="Em Feng, NAD+ e ATP aumentaram no contraste de retina de rato.",
        against="A relação proporcional não superou a referência simples. Os resultados dependem da escala.",
        missing="ATP e redox pareados por classe, com validação independente em cones.",
    ),
    "C": dict(
        title="Glia e regeneração",
        short="Reserva funcional",
        hypothesis="Marcadores gliais identificam integração funcional?",
        support="O contraste do painel progenitor é positivo em SMART.",
        against="O contraste de ciclo em SMART é negativo. A acuidade admite explicações rivais.",
        missing="Destino, sobrevivência e função pareados por unidade. Marcadores não demonstram visão.",
    ),
}


def inputs(key):
    return sorted(
        set(
            SHARED
            + list(ADAPTERS[key].FILES)
            + [f"protocols/lab/{key}.json", CATALOG[READERS[key]].source]
        )
    )


def check_inputs(key):
    require_current_source()
    pinned = json.loads((ROOT / "manifests/lab/inputs.json").read_bytes())
    actual = hashes(inputs(key), ROOT)
    for path, sha in actual.items():
        if pinned.get(path) != sha:
            raise ValueError(f"Entrada divergente da edição congelada: {path}")
    return actual


def analyze(key):
    paths = check_inputs(key)
    audit = CATALOG[READERS[key]].execute()
    return {
        **ADAPTERS[key].analyze(ROOT),
        "reader": audit,
        "mode": "REANÁLISE",
        "dataset_hashes": paths,
    }


def index():
    out = {}
    for name, path in INDEX.items():
        with (ROOT / path).open(encoding="utf8", newline="") as f:
            out[name] = list(csv.DictReader(f))
    return out
