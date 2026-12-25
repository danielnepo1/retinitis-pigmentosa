"""Retrospective audit. It does not allow adjusting templates or revealing virtual states."""

from collections import defaultdict
import csv
from functools import lru_cache
import hashlib
import io
import math
import re
from statistics import fmean
import unicodedata

from retina_english import source
ROOT = source()
from retina_lab.evidence.registry import analyze, check_inputs

_SURFACE = "resultados/fase4/rho/predicoes.csv"
_REGIONS = "resultados/fase5_ext/liso/regioes.csv"
_CONTRASTS = "resultados/fase5_ext/liso/contrastes.csv"
_MARKERS = "resultados/fase5_ext/energia/marcadores.csv"
_MAE = "resultados/fase5_ext/energia/arr3_mae.csv"
_BASE = "dados/publicacoes.csv"
_EXT = "literatura/indice.csv"
# Additional entries for the selection of manifests/lab/inputs.json, as set out in SHA 855a66f.
PINNED = {
    _SURFACE: "f85630eda31dc6bd2ead5023fb434222c44fb774b3891753c83372d8fe925eff",
    _REGIONS: "409058f039387c96b27f2b141dbffb16a755ce4e162e0de310dd9f8fbef50cea",
    _CONTRASTS: "52bb85246e36d6083be37b500d95904ea9da967daef37e91f8ae1f94c3cd278f",
    _MARKERS: "682768207de3bce1fd8220e6b64893fc365dbcda8840f90630293e9976a2b407",
    _MAE: "acc0b46c7c71219297e3e7097252e1bdc7a341a43e5feced961e8eca934bf392",
    _BASE: "1a74ee6b27633b3586b065d84ff418e838fa7849ffb3084c8d545d3114e5783a",
    _EXT: "9df6448a45c7bfdca82a8fb1a48c02183478c2036873fb78361efcf1b0c4dd1b",
}


def _rows(path, hashes=PINNED):
    data = (ROOT / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != hashes[path]:
        raise ValueError(f"Diverging source in the frozen edition: {path}")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))


def _equal(actual, expected):
    if not math.isclose(actual, float(expected), rel_tol=0, abs_tol=1e-8):
        raise ValueError("Diverging reproduction of reference derivatives")


def _metric(label, value, unit):
    return {"label": label, "value": value, "unit": unit}


def _position_mae(records):
    """A trade contributes within a position. Each position has the same weight."""
    errors = defaultdict(list)
    for pos, actual, predicted in records:
        errors[pos].append(abs(float(actual) - float(predicted)))
    return fmean(map(fmean, errors.values()))


def _rho(data):
    rows = [r for r in _rows(_SURFACE) if r["ensaio"] == "Roushar" and r["recorte"] == "total"]
    if (
        len(rows) != 119
        or len({r["troca"] for r in rows}) != 119
        or len({r["posicao"] for r in rows}) != 86
        or any(r["posicao"] != r["fold"] for r in rows)
    ):
        raise ValueError("Diverging surface partition")
    historical = data["details"]["Referências históricas"]["Fase 4 • superfície Apo, MAE log10"]
    for model in ("M0", "M3", "S"):
        mae = _position_mae((r["posicao"], r["observado"], r[model]) for r in rows)
        _equal(mae, historical[model])
        data["metrics"].append(_metric(f"Roushar · MAE {model}", mae, "log₁₀ fluorescência"))
    hashes = data["dataset_hashes"]
    manian = {r["troca"]: r for r in _rows("manifests/fase5_ext/rho_manian.csv", hashes)}
    directed = list(_rows("manifests/fase5_ext/rho_s2.csv", hashes))
    high = [r for r in directed if float(manian[r["troca"]]["T"]) >= 0.7]
    low = [r for r in high if float(r["resposta"]) < 0.7]
    if (len(high), len(low)) != (23, 9):
        raise ValueError("Disagreements of Scott Diversified")
    reserved = [
        r
        for r in _rows("resultados/fase5_ext/rho/predicoes.csv", hashes)
        if r["particao"] == "transferência" and r["painel"] == "colônias"
    ]
    training = {r["troca"][1:-1] for r in directed}
    testing = {r["posicao"] for r in reserved}
    if training & testing or (len(training), len(testing)) != (33, 20):
        raise ValueError("Common position or incompatible partition")
    for model in ("M0", "M3"):
        mae = _position_mae(
            (r["posicao"], r["observado"], r["previsto"]) for r in reserved if r["modelo"] == model
        )
        _equal(mae, data["details"]["Transferência"]["MAE"][model])
    return [
        "Roushar · 119 trocas em 86 posições. Separar fundo e desvio não reduziu o MAE frente ao tráfego composto.",
        "Scott · 9 de 23 trocas de tráfego alto apresentaram sinal baixo. Cinco persistem com margens.",
        "Na transferência para 20 posições sem sobreposição, M3 errou mais que a média do treino.",
    ]


def _energy(data):
    table = {
        (r["ensaio"], r["grupo"]): float(r["media"])
        for r in _rows("resultados/fase5/metabolismo/feng_grupos.csv", data["dataset_hashes"])
    }
    atp, nad = (table[key, "RCS+NMN"] / table[key, "RCS+water"] for key in ("ATP", "NAD+"))
    scores = data["details"]["Feng · retina de rato RCS"]["teste_ATP_RCS"]
    for name, prediction in (("Persistência", 1.0), ("Proporcional", nad)):
        _equal(abs(atp - prediction), scores[name]["erro_absoluto"])
    interval = data["details"]["Sokolov · retina P4"]["intervalo_ganho_proporcional_F5"]
    if not interval[0] <= 0 <= interval[1]:
        raise ValueError("Miscellaneous P4 uncertainty")
    return [
        "Feng · erro proporcional de NAD+ para ATP maior que o da persistência em retina de rato.",
        "Wögenstein · para o sensor de ATP em P23H, a referência de bastonetes superou a média WT.",
        "Xue · no painel 4B de cones, a previsão pelo lactato não superou a razão constante.",
        "Sokolov · em P4, o intervalo de ganho inclui zero. A conclusão é sensível à escala.",
    ]


def _glia(data):
    rows = list(_rows("resultados/fase5/glia/prox1_perfis.csv", data["dataset_hashes"]))
    for marker in ("ciclo", "progenitor"):
        ratios = defaultdict(list)
        for r in rows:
            if (r["serie"], r["filtro"], r["selecao"], r["marcador"]) == (
                "GSE290470",
                "principal",
                "linhagem",
                marker,
            ):
                ratios[r["dia"], r["grupo"]].append(100 * int(r["positivas"]) / int(r["total"]))
        effects = [fmean(ratios[t, "anti_Prox1"]) - fmean(ratios[t, "controle"]) for t in ("0", "4")]
        _equal(
            effects[1] - effects[0],
            data["details"]["prox1"]["SMART"]["principal"][marker]["interacao_pp"],
        )
    return [
        "Lee · no painel SMART a interação de ciclo é negativa e a de progenitor é positiva.",
        "CLRN1 em RPGR muda de direção entre D150 e D200. Um pool por condição e dia limita a inferência.",
        "No diagnóstico algébrico de acuidade rd10, preservação e integração podem explicar o mesmo contraste.",
    ]


def regions():
    """Regional RNA media in healthy RPE. They are not a cell image."""
    rows = [r for r in _rows(_REGIONS) if r["gene"] == "IDUA" and r["minimo_nucleos"] == "20"]
    names = {"macula": "macula", "periferia_temporal": "temporal"}
    if (
        len(rows) != 2
        or {r["regiao"] for r in rows} != names.keys()
        or any(r["doadores"] != "4" for r in rows)
    ):
        raise ValueError("Insufficient regional IDUA coverage")
    return {names[r["regiao"]]: float(r["mediana_cpm"]) for r in rows}


def _integration():
    """Tests the energy–marker bridge on the only common scale, the experimental condition."""
    hashes = check_inputs("B")
    rows = list(_rows(_MARKERS))
    (control,) = [r for r in rows if r["grupo"] == "Control"]
    tested = [r for r in rows if r["grupo"] != "Control"]
    scores = {r["regra"]: r for r in _rows(_MAE)}
    metrics = []
    for key, label in (("atp", "ATP tecidual"), ("constante", "Constante")):
        errors = []
        for r in tested:
            target = float(r["arr3_por_100um"]) / float(control["arr3_por_100um"])
            _equal(target, r["razao_arr3"])
            estimate = 1.0 if key == "constante" else float(r["razao_atp"])
            errors.append(abs(estimate - target))
        _equal(len(errors), scores[key]["n_bracos"])
        _equal(fmean(errors), scores[key]["mae"])
        metrics.append(_metric(f"Arr3 · MAE {label}", fmean(errors), "razão por condição"))
    paired = {
        r["minimo_nucleos"]: float(r["mediana_log2_macula_periferia"])
        for r in _rows(_CONTRASTS)
        if r["gene"] == "IDUA" and float(r["pseudocontagem_cpm"]) == 1
    }
    for threshold in ("20", "50"):
        metrics.append(
            _metric(
                "IDUA · mínimo de " + threshold + " núcleos", paired[threshold], "log₂ mácula/periferia"
            )
        )
    limits = list(_rows("resultados/fase5_ext/clinica/limites.csv", hashes))
    if not all(float(r["diferenca_min_pp"]) < 0 < float(r["diferenca_max_pp"]) for r in limits):
        raise ValueError("Review functional agreement interval")
    return dict(
        title="Integração multiescala",
        summary="Os contrastes entre energia e marcação podem ser comparados por grupo. Faltam vínculos para prever função por célula.",
        findings=[
            "Em quatro condições de explante, o ATP tecidual errou mais que a constante ao antecipar a razão de marcação Arr3.",
            "IDUA · a mediana dos contrastes pareados muda de sinal ao exigir 50 núcleos em vez de 20.",
            "PIONEER · os totais publicados permitem associações dos dois sinais entre FST e tarefas nos três cenários de faltantes.",
        ],
        limitations=[
            "As quatro condições compartilham um controle. Não há pareamento demonstrado entre os animais dos dois ensaios.",
            "O mapa de IDUA resume quatro doadores saudáveis. O contraste pareado não é a razão das medianas da imagem.",
            "Bloqueada a inferência de recuperação visual por ATP, marcação, proliferação ou anatomia isolados.",
        ],
        metrics=metrics,
        dataset_hashes=hashes,
        regions=regions(),
        connections=[
            dict(link="ATP → Arr3", status="EXPLORATÓRIO", scope="Médias por condição em explante"),
            dict(link="IDUA → mapa de EPR", status="EXPLORATÓRIO", scope="CPM por região saudável"),
            dict(
                link="Energia → função dos cones",
                status="BLOQUEADO",
                scope="Sem observações vinculadas por unidade",
            ),
            dict(link="FST → tarefas", status="BLOQUEADO", scope="Sem tabulação conjunta por visita"),
        ],
    )


_EXTRA = {"A": [_SURFACE], "B": [], "C": [], "D": [_MARKERS, _MAE, _CONTRASTS, _REGIONS]}
_SOURCES = {
    "A": [
        "docs/lab/rho.md",
        _SURFACE,
        "resultados/fase5_ext/rho/predicoes.csv",
        "manifests/fase5_ext/rho_s2.csv",
    ],
    "B": [
        "docs/lab/energia.md",
        "resultados/fase5/metabolismo/feng_grupos.csv",
        "resultados/fase5_ext/energia/razoes.csv",
    ],
    "C": [
        "docs/lab/glia.md",
        "resultados/fase5/glia/prox1_perfis.csv",
        "resultados/fase5/glia/organoides_pseudobulk.csv",
    ],
    "D": [_MARKERS, _MAE, _REGIONS, _CONTRASTS, "resultados/fase5_ext/clinica/limites.csv"],
}


def assess(key: str):
    if not isinstance(key, str) or key not in _SOURCES:
        raise ValueError("Unknown line of evidence")
    if key == "D":
        data = _integration()
    else:
        data = analyze(key)
        data["findings"] = {"A": _rho, "B": _energy, "C": _glia}[key](data)
    data["dataset_hashes"].update({source: PINNED[source] for source in _EXTRA[key]})
    return {
        **{
            field: data[field]
            for field in ("title", "summary", "findings", "limitations", "metrics", "dataset_hashes")
        },
        "mode": "REANÁLISE",
        "fidelity": "F2",
        "sources": list(_SOURCES[key]),
        "connections": data.get("connections", []),
        "regions": data.get("regions"),
        "scope": "Reprodução retrospectiva de agregados conhecidos. Sem confirmação prospectiva ou clínica.",
    }


def _fold(text):
    return "".join(
        c for c in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(c)
    )


@lru_cache(maxsize=1)
def _catalog():
    entries = {}
    excluded = set()
    for path in (_BASE, _EXT):
        for row in _rows(path):
            pmid = row["pmid"]
            if row["retratado"] != "nao":
                excluded.add(pmid)
            entries[pmid] = entries.get(pmid, {}) | row
    records = []
    for pmid, row in entries.items():
        if pmid in excluded:
            continue
        topics = row.get("temas", "").replace("_", " ")
        item = dict(
            pmid=pmid,
            title=row["titulo"],
            year=int(row["ano"]),
            author=row["primeiro_autor"],
            journal=row["revista"],
            doi=row["doi"],
            url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            topics=topics,
            preprint="preprint" in row["tipos"].casefold(),
        )
        text = _fold(
            " ".join(
                [
                    pmid,
                    row["ano"],
                    row["titulo"],
                    row["primeiro_autor"],
                    row["revista"],
                    row["doi"],
                    topics,
                    row.get("simbolos_titulo", ""),
                ]
            )
        )
        records.append((text, item))
    return sorted(records, key=lambda pair: (pair[1]["year"], int(pair[1]["pmid"])), reverse=True)


_SYNONYMS = {
    "rodopsina": ("rhodopsin", "rho"),
    "rho": ("rhodopsin", "rho"),
    "retinose": ("retinitis", "retinose"),
    "pigmentar": ("pigmentosa", "pigmentar"),
    "cones": ("cones", "cone"),
    "retina": ("retina", "retinal"),
    "fotoreceptores": ("photoreceptor", "photoreceptors"),
    "fotorreceptores": ("photoreceptor", "photoreceptors"),
    "bastonetes": ("rods", "rod"),
    "energia": ("energy", "atp", "energetics"),
    "regeneracao": ("regenerat", "regeneracao"),
    "sinalizacao": ("signaling", "signalling"),
}


def library(query=""):
    """Local search, by intersection of words, a record by PMID, unrepresented."""
    if not isinstance(query, str) or len(query) > 120:
        raise ValueError("Use up to 120 characters in search")
    terms = []
    for part in _fold(query).split():
        if part in ("de", "a", "do", "da", "e", "em", "dos", "das"):
            continue
        options = _SYNONYMS.get(part, (part,))
        end = (
            r"(?![a-z0-9])"
            if part in {"rho", "rodopsina", "cones", "bastonetes"} or part.isdigit()
            else ""
        )
        terms.append(re.compile(r"(?<![a-z0-9])(?:" + "|".join(map(re.escape, options)) + r")" + end))
    found = []
    for text, item in _catalog():
        if all(term.search(text) for term in terms):
            found.append(item.copy())
            if len(found) == 30:
                break
    return found
