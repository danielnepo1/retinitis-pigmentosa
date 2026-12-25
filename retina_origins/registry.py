"""As tabelas Markdown são a fonte única das fichas de pesquisa."""

from retina_matrix.validation import check

from . import DATA, DOCS
from .empirical import read_rows


def table(file, prefix, fields):
    rows = {}
    for line in (DOCS / file).read_text(encoding="utf8").splitlines():
        if line.startswith("| " + prefix) and line[3:4].isdigit():
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            row = dict(zip(fields.split(), cells, strict=True))
            key = row["id"]
            check(all(cells) and key not in rows, f"Registro vazio ou duplicado em {file}")
            if "pmids" in row:
                row["pmids"] = row["pmids"].split()
            rows[key] = row
    return rows


def registry():
    questions = table("PERGUNTAS.md", "Q", "id pergunta motivo evidencia rivais medidas refutar pmids")
    edges = table("MAPA_CAUSAL.md", "E", "id de para sinal atraso processo contexto desenho "
                  "unidade_incerteza favor contra refutar pmids")
    plans = table("PROTOCOLOS.md", "P", "id qid H1 H2 H3 previsao proxima")
    results = table("RELATORIO_CIENTIFICO.md", "P", "id nivel favor contra falta resultado pmids")
    methods = (DOCS / "PROTOCOLOS.md").read_text(encoding="utf8").splitlines()
    for name, plan in plans.items():
        prefix = f"**{name}.** "
        (method,) = (line.removeprefix(prefix) for line in methods if line.startswith(prefix))
        plan["metodo"] = method
    sources = read_rows(DATA / "fontes.csv")
    pmids = {s["pmid"] for s in sources}
    check(len(pmids) == len(sources), "Fonte duplicada")
    check(set(questions) == {f"Q{i:02}" for i in range(1, 17)}, "Banco incompleto")
    check(list(plans) == list(results) == [f"P{i}" for i in range(1, 6)]
          and [p["qid"] for p in plans.values()] == ["Q02", "Q05", "Q08", "Q10", "Q11"],
          "Campanhas divergentes")
    for row in [*questions.values(), *edges.values(), *results.values()]:
        check(set(row["pmids"]) <= pmids, "Referência desconhecida em " + row["id"])
    check(set(edges) == {f"E{i:02}" for i in range(1, 17)}, "Relações incompletas")
    nodes = set("BCSEMUGIX")
    check({e[k] for e in edges.values() for k in ("de", "para")} == nodes, "Compartimentos")
    for e in edges.values():
        check(e["sinal"] in ("+", "−", "?") and e["atraso"] in ("0", "1")
              and (e["atraso"] != "0" or e["sinal"] == "?"), "Orientação indevida")
    return dict(questions=questions, relations=edges, protocols=plans, results=results)


def panel(records):
    cards = []
    for key, plan in records["protocols"].items():
        qid = plan["qid"]
        cards.append(dict(records["results"][key], qid=qid,
                          pergunta=records["questions"][qid]["pergunta"],
                          hipoteses=[plan[f"H{i}"] for i in (1, 2, 3)], proxima=plan["proxima"]))
    return {"campaigns": cards}
