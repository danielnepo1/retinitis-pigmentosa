"""Extrair leituras agregadas dos JPEG originais de Wögenstein et al., DOI 10.1126/sciadv.aeg8687.

Usar somente com o PDF CC BY 4.0 identificado. O caminho de produção usa a tabela
derivada versionada, sem PDF, rede, Pillow ou Poppler.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np


PDF = "a1972ff248f5dadcc5ef9b23f747cf1e42ce2d00e90e3839dc33233cfd4c52a0"
SUPPLEMENT = "d68772a25583923f1f8f3c3e0e24d4c497780cc6d4116acf36687a5624ef1585"
PLATES = {
    4: "16123307aeade66d8b2960251533a0c72eb0c655483f2c7285f9e1d602c8bdb1",
    8: "727e8edff2011d4f236c384f0fcd72aaa95c89c03d85823906a4b8533751b6c9",
}
# Manual, origem superior esquerda. Página, x em 0 e 35 min, y em 1,4 e 2,4 ns,
# limites da janela vertical de busca, limiar cromático da linha central.
PANELS = {
    "2Da": (4, 181.5, 779.0, 1036, 1434.5, 1183, 1360, 65),
    "2Db": (4, 994, 1604, 1034.5, 1441.5, 1183, 1360, 70),
    "5B": (8, 944.5, 1632, 157.5, 594.5, 278, 503, 120),
    "5D": (8, 181.5, 864.5, 888.5, 1343.5, 992, 1250, 43),
}


def _check(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError("A versão desta imagem não corresponde às coordenadas conferidas.")


def _trace(img, panel):
    page, x0, x35, y14, y24, lo, hi, threshold = PANELS[panel]
    points = []
    # Amostrar o traço impresso em grade de 25 s. 1,25–3,33 min de basal,
    # 3,75–23,33 min de transferência, antes da segunda mudança de meio.
    for tick in range(3, 57):
        x = round(x0 + tick * (25 / 60) * (x35 - x0) / 35)
        w = img[lo:hi, x - 2 : x + 3]
        color = w[:, :, 1] - w[:, :, 0] if page == 4 else w[:, :, 2] - w[:, :, 1]
        region = np.flatnonzero(np.convolve(np.median(color, axis=1) > 10, np.ones(4), "same") >= 3)
        if len(region) < 6 or region.min() == 0 or region.max() >= len(w) - 1:
            raise ValueError(f"Faixa da curva não identificada em {panel}, índice {tick}.")
        # Média ± DP delimita uma faixa simétrica. Filtrar pontilhados das bordas
        # e tinta preta do traço oblíquo antes de procurar a média.
        center = (region.min() + region.max() - 1) / 2
        inside = abs(np.arange(len(w)) - center) <= min(7, 0.3 * np.ptp(region))
        rows, _ = np.where(inside[:, None] & (color > threshold))
        masked = len(rows) < 6
        y = center if masked else float(rows.mean())
        if abs(y - center) > 4:
            raise ValueError(f"Leituras do traço incompatíveis em {panel}, índice {tick}.")
        points.append([tick * 25, x, round(float(y + lo), 4), float(center + lo), bool(masked)])
    return dict(page=page, x_0_35min=[x0, x35], y_1p4_2p4ns=[y14, y24], points=points)


def extract(pdf):
    from PIL import Image

    _check(pdf, PDF)
    traces = {}
    with tempfile.TemporaryDirectory() as tmp:
        for page, sha in PLATES.items():
            base = Path(tmp) / str(page)
            subprocess.run(
                [
                    "pdfimages",
                    "-j",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    str(Path(pdf).resolve()),
                    str(base),
                ],
                check=True,
                timeout=30,
            )
            path = base.with_name(base.name + "-000.jpg")
            _check(path, sha)
            with Image.open(path) as im:
                img = np.asarray(im, dtype=np.int16)
            for panel, desc in PANELS.items():
                if desc[0] == page:
                    traces[panel] = _trace(img, panel)
    return dict(
        citation="Wögenstein et al., Science Advances (2026), DOI 10.1126/sciadv.aeg8687, Fig. 2D(a,b), 5B,D.",
        license="CC BY 4.0",
        changes="Amostragem digital da linha da média e do centro da faixa colorida. Sem microdados.",
        url="https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/PMC13644791.1.pdf",
        sha256=PDF,
        jpeg_sha256={str(p): v for p, v in PLATES.items()},
        columns=["graphic_seconds", "x_px", "mean_y_px", "band_center_y_px", "center_fallback"],
        panels=traces,
    )


def extract_supplement(pdf):
    """Traços vetoriais das médias dos painéis de estabilidade e recuperação."""
    _check(pdf, SUPPLEMENT)
    import pymupdf

    with pymupdf.open(pdf) as document:
        drawings = document[2].get_drawings()
    panels = {}
    for key, x_axis, y_axis, path, count in [("S2A", 10, 11, 15, 79), ("S2C", 2, 3, 7, 80)]:
        x_ticks = drawings[x_axis]["items"]
        y_ticks = drawings[y_axis]["items"]
        # Os últimos marcadores de 35 min têm pequeno deslocamento gráfico.
        # Usar a escala comum de 0 a 30 min nos dois painéis.
        x0, x30 = x_ticks[-2][1].x, x_ticks[1][1].x
        y14, y24 = y_ticks[-2][1].y, y_ticks[0][1].y
        items = drawings[path]["items"]
        if (
            len(items) != count
            or not all(item[0] == "l" for item in items)
            or any(u[2] != v[1] for u, v in zip(items, items[1:]))
            or items[0][1] != items[0][2]
        ):
            raise ValueError("Traço vetorial incompatível.")
        points = [[round(i[2].x, 4), round(i[2].y, 4)] for i in items]
        panels[key] = dict(
            x_0_30min=[round(x0, 4), round(x30, 4)],
            y_1p4_2p4ns=[round(y14, 4), round(y24, 4)],
            points=points,
        )
    return dict(
        citation="Wögenstein et al., Science Advances (2026), DOI 10.1126/sciadv.aeg8687, Fig. S2A,C.",
        license="CC BY 4.0",
        changes="Extração dos vértices da média em coordenadas do PDF. Sem microdados.",
        url="https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/sciadv.aeg8687_sm.pdf",
        sha256=SUPPLEMENT,
        columns=["x_pt", "y_pt"],
        panels=panels,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--supplement", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            (extract_supplement if args.supplement else extract)(args.pdf),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )
