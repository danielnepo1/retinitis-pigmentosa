"""Contrato JSON fechado. Nenhuma expressão do pesquisador é executada."""

import json
import math
import re
from dataclasses import dataclass

from retina_lab.core.identity import encode

from ..bench import DEFAULT_INSTRUMENT, MODELS, cost, validate_instrument

NOTICE = "Pesquisa computacional · Sem uso clínico"
DOMAIN = "F1 sintético · Apenas o cenário, a janela e os instrumentos registrados. Sem calibração biológica."
SCOPE = {"evidence": "F1", "domain": DOMAIN, "notice": NOTICE, "clinical_n": 0}
UNITS = {
    "time": "τ",
    "start": "τ",
    "end": "τ",
    "signal": "u.a.",
    "margin": "u.a.",
    "chaperone": "adimensional",
    "stress": "adimensional",
    "glia": "adimensional",
    "noise": "u.a.",
    "lod": "u.a.",
    "resolution": "u.a.",
    "saturation": "u.a.",
    "batch_sd": "u.a.",
    "animal_sd": "u.a.",
    "drift": "u.a./τ",
    "missing": "probabilidade",
    "systematic_loss": "probabilidade",
    "calibration_failure": "probabilidade",
    "credits": "créditos simulados",
    "minutes": "minutos operacionais simulados",
    "animals": "animais simulados",
    "batches": "lotes",
    "n_per_group": "animais por grupo",
    "technical": "leituras por animal, canal e tempo",
    "bootstrap": "reamostragens",
    "rivals": "u.a.",
    "fraction": "adimensional",
    "expected_bits": "bits",
    "p_usable": "probabilidade",
    "se_ua": "u.a.",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def parse(raw):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "Chave JSON repetida.")
        return result

    return json.loads(raw, object_pairs_hook=unique)


def _fields(obj, names):
    require(
        isinstance(obj, dict) and obj.keys() == set(names.split()), "Campos inválidos em " + names
    )


def _between(x, lo, hi):
    return type(x) in (int, float) and lo <= x <= hi and math.isfinite(x)


def identifier(name):
    require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name), "ID inválido.")
    return name


def validate_primary(primary, p):
    _fields(primary, "model time direction margin")
    require(
        primary["model"] in p["models"]
        and _between(primary["time"], 0, 4)
        and primary["time"] in p["times"]
        and primary["direction"] in ("increase", "decrease")
        and _between(primary["margin"], p["instrument"]["resolution"], 1),
        "Desfecho fora do protocolo ou margem menor que a resolução.",
    )


def _validate(p):
    _fields(
        p,
        "id hypothesis primary seed groups models times batches n_per_group technical instrument budget bootstrap rivals",
    )
    if p["rivals"] is not None:
        _fields(p["rivals"], "null constant proportional")
        require(
            all(_between(x, -1, 1) for x in p["rivals"].values()) and p["rivals"]["null"] == 0,
            "Previsões rivais fora da escala instrumental.",
        )
    identifier(p["id"])
    h = p["hypothesis"]
    require(
        isinstance(h, str) and 10 <= len(h.strip()) <= 600 and h.isprintable(), "Hipótese inválida."
    )
    for key, low, high in [
        ("seed", 0, 2**53 - 1),
        ("batches", 3, 20),
        ("n_per_group", 6, 200),
        ("technical", 1, 10),
        ("bootstrap", 500, 5000),
    ]:
        require(
            type(p[key]) is int and low <= p[key] <= high, "Contagem ou semente inválida em " + key
        )
    n, b = p["n_per_group"], p["batches"]
    require(
        n % b == 0 and n >= 2 * b, "Exigem-se ao menos dois animais por braço e lote, com balanço."
    )
    groups = p["groups"]
    require(isinstance(groups, list) and 2 <= len(groups) <= 4, "Grupos inválidos.")
    roles, names = set(), set()
    for g in groups:
        _fields(g, "name role genotype chaperone stress glia start end")
        require(identifier(g["name"]) not in names, "Nome de braço repetido.")
        require(
            g["role"] in ("negative", "treatment", "positive", "sham") and g["role"] not in roles,
            "Papel de grupo inválido ou repetido.",
        )
        names.add(g["name"])
        roles.add(g["role"])
        require(g["genotype"] in ("WT", "mutant"), "Genótipo sem adaptador.")
        require(
            all(_between(g[k], 0, 1) for k in ("chaperone", "stress", "glia")),
            "Intensidade adimensional fora de [0, 1].",
        )
        require(
            _between(g["start"], 0, 4) and _between(g["end"], 0, 4) and g["start"] < g["end"],
            "Janela inválida em τ.",
        )
    require({"negative", "treatment"} <= roles, "Faltam controle negativo e/ou intervenção.")
    times, models = p["times"], p["models"]
    require(
        isinstance(models, list)
        and models
        and all(isinstance(m, str) and m in MODELS for m in models)
        and len(set(models)) == len(models),
        "Selecione canais distintos da bancada.",
    )
    require(
        isinstance(times, list)
        and 1 <= len(times) <= 16
        and all(_between(t, 0, 4) for t in times)
        and sorted(set(times)) == times,
        "Cronograma inválido em τ.",
    )
    require(
        n * len(groups) * p["technical"] * len(times) * len(models) <= 50000,
        "Corrida grande demais.",
    )
    validate_instrument(p["instrument"])
    validate_primary(p["primary"], p)
    _fields(p["budget"], "credits animals minutes")
    for key, amount in cost(p).items():
        limit = p["budget"][key]
        require(
            type(limit) is int and amount <= limit <= 10**9,
            "Orçamento insuficiente ou inválido em " + key,
        )


@dataclass(frozen=True, init=False)
class ProtocolSpec:
    """A entrada livre vira uma cópia canônica sem referências mutáveis ao chamador."""

    _data: bytes

    def __init__(self, protocol):
        require(isinstance(protocol, dict), "Forneça um protocolo JSON.")
        p = parse(encode(protocol))
        p.setdefault("rivals", None)
        cfg = p.get("instrument", {})
        require(isinstance(cfg, dict), "Configuração de instrumento inválida.")
        p["instrument"] = DEFAULT_INSTRUMENT | cfg
        _validate(p)
        object.__setattr__(self, "_data", encode(p))

    def as_dict(self):
        return parse(self._data)
