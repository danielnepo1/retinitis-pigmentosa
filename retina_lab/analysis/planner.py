"""Julgamentos ordinais de prioridade, nunca probabilidade ou eficácia."""

WEIGHTS = dict(lacuna=3, discriminacao=3, dados=2, economia=1, reproducao=1)
OPTIONS = [
    (
        "Chen · tráfego versus Light em posições reservadas",
        (3, 3, 0, 3, 3),
        "BLOQUEADO",
        "Obter e validar S02 final antes do teste. Sem substituição por Scott.",
    ),
    (
        "ATP · estabilidade a escalas e modelos M0–M4",
        (2, 2, 2, 3, 2),
        "EXPLORATÓRIO",
        "Reexecutar B com mecanismos distintos e confrontar os resíduos por domínio.",
    ),
    (
        "Glia · separar preservação de integração",
        (3, 3, 0, 1, 2),
        "BLOQUEADO",
        "Exige dados conjuntos de destino e função. C testa apenas a ambiguidade.",
    ),
    (
        "IDUA · sensibilidade à cobertura no EPR",
        (1, 1, 2, 3, 2),
        "EXPLORATÓRIO",
        "Estender o adaptador regional mantendo os quatro pares e limiares separados.",
    ),
    (
        "USH2A · previsão longitudinal da zona elipsoide",
        (2, 2, 0, 2, 2),
        "BLOQUEADO",
        "Requer dados RUSH2A autorizados e separação por pessoa.",
    ),
]


def rank():
    rows = []
    for title, scores, status, reason in OPTIONS:
        factors = dict(zip(WEIGHTS, scores, strict=True))
        score = sum(v * WEIGHTS[k] for k, v in factors.items())
        rows.append(dict(title=title, status=status, reason=reason, score=score, factors=factors))
    return sorted(rows, key=lambda r: (-r["score"], r["title"]))
