"""Extração opcional das planilhas abertas. Não baixa ou sobrescreve arquivos."""

from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean
import sys

from retina_matrix.validation import check

BOOKS = {
    "caruso.xlsx": "04e069b6a07a2eb7c18e52384f7ac5553c2ca41fe89c0ca553366297615b2aa0",
    "megaw.xlsx": "908cbe17f6e2f64c7530df29490d31845412cd8255207e7cd9c7dff84a6bd50c",
}


def book(path):
    from openpyxl import load_workbook

    check(sha256(path.read_bytes()).hexdigest() == BOOKS[path.name], "Edição XLSX divergente")
    return load_workbook(path, read_only=True, data_only=True)


def extract(folder):
    wb = book(folder / "megaw.xlsx")
    sheet = wb["Fig 3 - OS length and PRCD WB"]
    rows = list(sheet.iter_rows(min_row=42, max_row=47, max_col=4, values_only=True))
    check([r[0] for r in rows] == ["WT"] * 3 + ["mut"] * 3, "Grupos de Megaw")
    # D é publicado separadamente. Reconstituir a coluna C com sua precisão de 0,01.
    check(all(round(b / d, 2) == c for _, b, c, d in rows), "Normalização PRCD")
    result = {"PRCD": [[r[3] for r in group] for group in (rows[:3], rows[3:])]}
    wb.close()

    wb = book(folder / "caruso.xlsx")
    fig1 = dict(enumerate(wb["Figure 1"].values, 1))
    for endpoint, start in (("rod_uV", 5), ("cone_uV", 21)):
        result[endpoint] = {}
        for i, age in enumerate((4, 6, 8)):
            row = fig1[start + i]
            check(row[17] == row[27] == f"{age} Weeks", "Idade ERG")
            result[endpoint][age] = [
                [x for x in row[j:j + 8] if x is not None] for j in (18, 28)
            ]
    result["onl_um"] = {}
    # Uma média de 12 excentricidades por coluna da planilha. Sem chave entre painéis.
    for age, start, sizes in [(4, 5, (5, 7)), (6, 23, (6, 5)), (8, 41, (5, 7))]:
        result["onl_um"][age] = []
        for first, size in zip((1, sizes[0] + 3), sizes):
            check([fig1[start + i][first - 1] for i in range(13)]
                  == list(range(-1800, 1801, 300)), "Grade ONL")
            result["onl_um"][age].append([
                fmean(fig1[start + i][col] for i in range(13) if i != 6)
                for col in range(first, first + size)
            ])

    fig4 = dict(enumerate(wb["Figure 4"].values, 1))
    result["m3_pmol_ug"] = {}
    for tissue, start in (("retina", 20), ("epr_coroide", 34)):
        block = result["m3_pmol_ug"][tissue] = {}
        for i, label in enumerate(("3PG", "Pyruvate", "Lactate")):
            row = fig4[start + i]
            check(row[0] == label, "Analito divergente")
            block[label] = {30: [row[1:3], row[5:7]], 90: [row[3:5], row[7:9]]}
    wb.close()
    return result


if __name__ == "__main__":
    print(json.dumps(extract(Path(sys.argv[1])), indent=2, allow_nan=False))
