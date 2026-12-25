"""Distingue o teste de superfície de RHO dos controles de sinal em levedura."""

from collections import defaultdict
from statistics import fmean, median

from .evidence import _equal, _metric, _position_mae, _rows

_CONTROLS = "manifests/fase5_ext/rho_colonias.csv"
_NORMALIZATION = "resultados/fase5_ext/rho/normalizacao.csv"
_PREDICTIONS = "resultados/fase5/rho/predicoes.csv"
_PERFORMANCE = "resultados/fase5/rho/desempenho.csv"
_CONTRASTS = "resultados/fase5/rho/contrastes.csv"
# Edições fixadas em manifests/{fase5_ext,fase5}/integridade.csv.
_HASHES = {
    _CONTROLS: "f67fac69bbf24464f48d86e52233119a5768007145b0199f09ec81b8187e4781",
    _NORMALIZATION: "86adb169fc551cce370932fc750cf3cb0359226aa5d3a50d1c86958c3d57cbc1",
    _PREDICTIONS: "ae508aa8acce61b0b627896d838563ca17721ab10f8d59c5f0e28044e9df812e",
    _PERFORMANCE: "7e8d8f79ee9d8ac789e1df7700121b116f59d5f5b87f00f6206c3f20ff516d03",
    _CONTRASTS: "0bdc4deeeccbed1ce9732a789d4a35c60678e19bcd49adf13b56ca6dbadb4fe1",
}


def _controls():
    samples = defaultdict(list)
    for row in _rows(_CONTROLS, _HASHES):
        if row["troca"] in ("WT", "VETOR"):
            samples[row["tabela"], row["troca"]].append(float(row["sinal"]))
    tables = sorted({t for t, _ in samples})
    # Verificação contra os denominadores publicados. Nenhuma troca entra no ajuste.
    for row in _rows(_NORMALIZATION, _HASHES):
        for kind, column in (("WT", "WT"), ("VETOR", "vetor")):
            _equal(median(samples[row["tabela"], kind]), row[column])
    folds = []
    for test in tables:
        train = [table for table in tables if table != test]
        fold = dict(train=train, test=test)
        for kind in ("WT", "VETOR"):
            values = samples[test, kind]
            prediction = median(median(samples[t, kind]) for t in train)
            fold[kind] = dict(
                n=len(values),
                observed=median(values),
                observed_range=[min(values), max(values)] if len(values) > 1 else None,
                predicted=prediction,
                absolute_error=abs(median(values) - prediction),
            )
        fold["net_signal"] = fold["WT"]["observed"] - fold["VETOR"]["observed"]
        folds.append(fold)
    return dict(
        unit="u.a.",
        folds=folds,
        mae={kind: fmean(f[kind]["absolute_error"] for f in folds) for kind in ("WT", "VETOR")},
    )


def _surface():
    """Reavalia as predições congeladas sem otimizar parâmetros sobre Roushar."""
    panels = defaultdict(list)
    for row in _rows(_PREDICTIONS, _HASHES):
        if row["ajuste"] == "dois_basais" and row["painel"] in ("McKee", "Transporte"):
            panels[row["painel"]].append(row)
    train, test = panels["McKee"], panels["Transporte"]
    fit_positions = {int(r["posicao"]) for r in train}
    test_positions = {int(r["posicao"]) for r in test}
    if (
        fit_positions & test_positions
        or (len(train), len(fit_positions), len(test), len(test_positions)) != (653, 47, 102, 74)
        or any(r["grupo"] != "externo" for r in test)
    ):
        raise ValueError("Partição de superfície inválida ou posições compartilhadas")

    def external(path):
        return [
            r
            for r in _rows(path, _HASHES)
            if r["painel"] == "Transporte" and r["ajuste"] == "dois_basais"
        ]

    mae = {}
    for row in external(_PERFORMANCE):
        model = row["modelo"]
        mae[model] = _position_mae((r["posicao"], r["observado"], r[model]) for r in test)
        _equal(mae[model], row["mae"])
    gain = mae["B"] - mae["A"]
    (contrast,) = external(_CONTRASTS)
    _equal(gain, contrast["ganho_mae"])
    return dict(
        unit="log₂ (+9-cis/Apo)",
        train=dict(panel="McKee", n=len(train), positions=sorted(fit_positions)),
        test=dict(panel="Roushar", n=len(test), positions=sorted(test_positions)),
        mae=mae,
        gain=gain,
        historical_ci95=[float(contrast[k]) for k in ("li95", "ls95")],
        historical_refit_ci95=[float(contrast[k]) for k in ("re_li", "re_ls")],
    )


def audit():
    """Auditoria descritiva. Nenhum parâmetro é transferido ao simulador."""
    surface = _surface()
    controls = _controls()
    lower, upper = surface["historical_ci95"]
    return dict(
        title="Instrumentos · superfície e sinal de RHO",
        summary="A calibração de superfície continua bloqueada. Os controles WT e vetor medem sinalização em levedura.",
        mode="REANÁLISE",
        fidelity="F2",
        calibrated=False,
        scope="Auditoria retrospectiva de medições publicadas. Sem validação clínica ou previsão visual.",
        findings=[
            "Superfície em HEK293T · ajuste em 653 trocas de McKee e avaliação em 102 de Roushar, sem posições em comum.",
            "Adicionar a resposta a YC-001 aumentou o erro médio. O intervalo nominal de 95% do ganho inclui zero.",
            "Scott · 12 leituras em quatro tabelas. Em cada rodada, três tabelas estimam os controles da quarta.",
            "O WT variou de 5,8 a 9,9 em S5.2. Em S5.3 e S5.5 há uma única leitura de cada controle.",
        ],
        limitations=[
            "Faltam controles instrumentais de superfície com replicação por lote. Erro de previsão não estima ruído físico.",
            "As quatro tabelas pertencem a três bibliotecas. Os extremos observados não dão intervalos de confiança.",
            "Os estudos de superfície compartilham plataforma e pesquisadores. A análise não mede função visual.",
        ],
        metrics=[
            _metric("Superfície · MAE " + name, surface["mae"][key], surface["unit"])
            for key, name in (("M0", "referência"), ("B", "basais"), ("A", "com YC-001"))
        ]
        + [
            _metric("Superfície · ganho B − A", surface["gain"], surface["unit"]),
            _metric("Ganho · IC 95% inferior", lower, surface["unit"]),
            _metric("Ganho · IC 95% superior", upper, surface["unit"]),
            _metric("Levedura · MAE do WT", controls["mae"]["WT"], controls["unit"]),
            _metric("Levedura · MAE do vetor", controls["mae"]["VETOR"], controls["unit"]),
        ],
        surface=surface,
        controls=controls,
        connections=[],
        regions=None,
        sources=[
            "docs/campaigns/INSTRUMENTOS.md",
            "docs/fase5/RHO.md",
            "docs/fase5/continuidade/RHO.md",
            *_HASHES,
        ],
        dataset_hashes=_HASHES.copy(),
    )
