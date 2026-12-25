"""Contraprova offline da extensão. Sem importar rotinas analíticas ou gravar dados."""
import argparse
import csv
import gzip
import hashlib
import tarfile
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import median
from xml.dom.minidom import parseString

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "resultados/fase5_ext"
MAN = ROOT / "manifests/fase5_ext"
CACHE = ROOT.parent / "scratch"
DIRECT = "dirigido"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index(path, fields, n):
    data = rows(path)
    table = {tuple(r[f] for f in fields.split()): r for r in data}
    assert len(data) == len(table) == n, path
    return table


def check(row, **values):
    for field, expected in values.items():
        actual = row[field]
        if isinstance(expected, str):
            assert actual == expected, (field, actual, expected)
        elif not abs(float(actual) - expected) < 5.1e-9:
            raise ValueError((field, actual, expected))


def xlsx(path):
    """Primeira folha, referências de célula e valores em cache."""
    with zipfile.ZipFile(path) as book:
        def elements(file, tag):
            return parseString(book.read("xl/" + file + ".xml")).getElementsByTagName(tag)

        words = ["".join(t.firstChild.data for t in s.getElementsByTagName("t") if t.firstChild)
                 for s in elements("sharedStrings", "si")]
        sheet = {}
        for c in elements("worksheets/sheet1", "c"):
            for v in c.getElementsByTagName("v"):
                if v.firstChild:
                    value = v.firstChild.data
                    sheet[c.getAttribute("r")] = words[int(value)] if c.getAttribute("t") == "s" else value
        return sheet


def sources(directed, manian):
    path = CACHE / "rho/scott.xlsx"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "2d727e906a8174819e1b6fa75fbf35c7a7e2e4f96722ad416922b5dd25aa3f77")
    sheet = xlsx(path)
    assert sheet["G3"] == "1" and sheet["G4"] == "0"
    assert sheet["D16"] == "V81Δ" and sheet["D38"] == "Q344-"
    assert set(int(r["linha"]) for r in directed.values()) == set(range(5, 41)) - {16, 38}
    for (k,), row in directed.items():
        i = row["linha"]
        assert sheet["D"+i] == k and sheet["C"+i] == k[1:-1]
        check(row, escuro_UA=float(sheet["E"+i]), luz_UA=float(sheet["F"+i]),
              resposta=float(sheet["G"+i]), semi_IC95=float(sheet["H"+i]))
    path = ROOT.parent / "rhocache/supplementary-table-1.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "36f6ea2982859321057e3d595cb6eb86a6e23d3d33dad318b8ab4f715fff9be9")
    raw = {r["protein"]: r for r in rows(path) if r["consequence"] == "missense"}
    assert len(raw) == 6612
    for (k,), row in manian.items():
        check(row, T=float(raw[k]["composite_score"]), EP=float(raw[k]["composite_SE"]),
              delta_YC001=float(raw[k]["YC-001 minus Vehicle"]))
    print("Fontes · S2, 34 trocas e Manian, 57 entradas")


def panels(directed):
    result = {DIRECT: {k: float(r["resposta"]) for (k,), r in directed.items()}}
    grouped = defaultdict(list)
    for r in index(MAN/"rho_colonias.csv", "tabela colonia", 41).values():
        if r["troca"] not in {"I256L", "G106R"}:
            grouped[r["tabela"], r["troca"]].append(float(r["sinal"]))
    for panel in ("colônias", "colônias sem fundo"):
        data = defaultdict(list)
        for (table, k), readings in grouped.items():
            if k in {"WT", "VETOR"}:
                continue
            blank = 0 if panel == "colônias" else median(grouped[table, "VETOR"])
            data[k].append((median(readings)-blank)/(median(grouped[table, "WT"])-blank))
        result[panel] = {k: median(v) for k, v in data.items()}
    return result


def position(k):
    return int(k[1:-1])


def segment(k):
    ends = [36, 61, 73, 96, 110, 133, 152, 173, 202, 224, 252, 274, 284, 309, 348]
    return next(i for i, end in enumerate(ends, 1) if position(k) <= end)


def covariates(k, ref):
    # Codificação por identidade, com ordem de colunas independente.
    aa = "ACDEFGHIKLMNPQRSTVWY"
    region = [0, 1, 2, 1][(segment(k)-1) % 4]
    return ([k[-1] == a for a in aa] + [k[0] == a for a in aa] +
            [region == i for i in range(3)] + [position(k)/348] +
            [float(ref[k,][field]) for field in ("carga_abs", "grantham", "hidro_abs")])


def fit(x, y, test):
    """Ridge dual. Entradas de treino separadas fisicamente do teste."""
    avg, sd = x.mean(0), x.std(0)
    sd[sd < 1e-8] = 1
    train = (x-avg)/sd
    alpha = np.linalg.solve(train @ train.T + np.eye(len(x)), y-y.mean())
    return y.mean() + ((test-avg)/sd @ train.T) @ alpha


def verify_rho(raw):
    directed = index(MAN/"rho_s2.csv", "troca", 34)
    manian = index(MAN/"rho_manian.csv", "troca", 57)
    if raw:
        sources(directed, manian)
    ref = index(ROOT/"resultados/fase4/rho/matriz.csv", "troca", 6612)
    outputs = OUT/"rho"
    pairs = index(outputs/"pares.csv", "painel troca", 80)
    gains = index(outputs/"ganhos.csv", "painel particao base ampliado", 32)
    perf = index(outputs/"desempenho.csv", "painel particao modelo", 32)
    preds = index(outputs/"predicoes.csv", "painel particao modelo troca", 800)
    summary = index(outputs/"concordancia.csv", "painel", 3)
    margins = index(outputs/"margens.csv", "troca", 34)
    panel = panels(directed)
    known = set(map(position, panel[DIRECT]))

    for name, targets in panel.items():
        keys = sorted(targets, key=position)
        t = np.array([float(manian[k,]["T"]) for k in keys])
        y = np.array([targets[k] for k in keys])
        for k, traffic, response in zip(keys, t, y, strict=True):
            check(pairs[name, k], T=traffic, resposta=response, segmento=segment(k), posicao=position(k))
            if name == DIRECT:
                lower = traffic - 1.96 * float(manian[k,]["EP"])
                upper = response + float(directed[k,]["semi_IC95"])
                top = traffic + 1.96 * float(manian[k,]["EP"])
                bottom = response - float(directed[k,]["semi_IC95"])
                check(margins[k,], t_menos=lower, t_mais=top, sinal_menos=bottom, sinal_mais=upper,
                      discordancia_margens=int(lower >= .7 > upper or bottom >= .7 > top))
        rho = np.corrcoef(rankdata(y), rankdata(t))[0, 1]
        quadrants = np.bincount(2*(t >= .7)+(y >= .7), minlength=4)
        check(summary[name,], spearman=rho, T0_sinal0=quadrants[0], T0_sinal1=quadrants[1],
              T1_sinal0=quadrants[2], T1_sinal1=quadrants[3])

        for mode in ("posição", "segmento", "transferência"):
            external = mode == "transferência"
            if external and name == DIRECT:
                continue
            test = [k for k in keys if not external or position(k) not in known]
            train = list(panel[DIRECT]) if external else test
            group = segment if mode == "segmento" else position
            pos = np.array(list(map(position, test)))
            groups = np.array(list(map(group, test)))
            if external:
                assert known & set(map(position, keys)) == {15, 164, 299}
                assert len(test) == 20 and not known.intersection(pos)
                if name == "colônias":
                    print("Transferência · T < 0,70 no teste",
                          [k for k in test if float(manian[k,]["T"]) < .7])
            observed = np.array([targets[k] for k in test])
            predicted = defaultdict(lambda: np.zeros(len(test)))
            folds = [None] if external else np.unique(groups)
            for fold in folds:
                held = np.ones(len(test), bool) if external else groups == fold
                use = [k for k in train if group(k) != fold]
                extra = list(np.array(test)[held])
                assert set(map(position, use)).isdisjoint(map(position, extra))
                r = np.array([(panel[DIRECT] if external else targets)[k] for k in use])
                b = np.array([covariates(k, ref) for k in use + extra])
                f = np.array([[float(manian[k,]["T"])] for k in use + extra])
                predicted["M0"][held] = r.mean()
                predicted["mediana"][held] = np.median(r)
                for m, x in [("T", f), ("B", b), ("M3", np.c_[b, f])]:
                    predicted[m][held] = fit(x[:len(r)], r, x[len(r):])

            unique = np.unique(pos)
            n = len(unique)
            indices = np.random.default_rng(4701).choice(n, (10000, n))
            losses = {}
            for model, estimate in predicted.items():
                err = np.abs(observed-estimate)
                losses[model] = np.array([err[pos == p].mean() for p in unique])
                if model == "mediana":
                    continue
                for i, k in enumerate(test):
                    check(preds[name, mode, model, k], observado=observed[i], previsto=estimate[i])
                lo, hi = np.percentile(losses[model][indices].mean(1), [2.5, 97.5])
                rmse = np.sqrt(np.mean([np.mean(err[pos == p]**2) for p in unique]))
                rho = np.corrcoef(rankdata(observed), rankdata(estimate))[0, 1] if np.ptp(estimate) else ""
                check(perf[name, mode, model], mae=losses[model].mean(), posicoes=n, li95=lo, ls95=hi,
                      n=len(test), dobras=len(folds), rmse=rmse, spearman=rho)
            for a, b in (("B", "M3"), ("M0", "M3"), ("M0", "T"), ("T", "M3")):
                d = losses[a] - losses[b]
                lo, hi = np.percentile(d[indices].mean(1), [2.5, 97.5])
                check(gains[name, mode, a, b], ganho_mae=d.mean(), li95=lo, ls95=hi)
            print(name, mode, "MAE", {m: round(float(v.mean()), 5) for m, v in losses.items()})
    print("RHO · 800 previsões, 32 linhas de desempenho e 32 contrastes com limites percentis")


def repeat_fit():
    """Retreino no painel dirigido. Multiplicidades como pesos, sem duplicar linhas."""
    d = rows(MAN/"rho_s2.csv")
    ref = index(ROOT/"resultados/fase4/rho/matriz.csv", "troca", 6612)
    y = np.array([float(r["resposta"]) for r in d])
    pos, p = np.unique([position(r["troca"]) for r in d], return_inverse=True)
    x = np.array([covariates(r["troca"], ref)+[float(ref[r["troca"],]["Manian_T"])] for r in d])
    rng = np.random.default_rng(5106)
    draws = []
    for freq in rng.multinomial(len(pos), np.ones(len(pos))/len(pos), size=2000):
        losses = np.zeros(4)
        for j in np.flatnonzero(freq):
            test = p == j
            train = (~test) & (freq[p] > 0)
            w = freq[p[train]]
            mu = np.average(y[train], weights=w)
            center = np.average(x[train], axis=0, weights=w)
            scale = np.sqrt(np.average((x[train]-center)**2, axis=0, weights=w))
            z = (x-center)/np.where(scale > 1e-8, scale, 1.)
            root = np.sqrt(w)
            predictions = [np.full(test.sum(), mu)]
            for sub in (z[:, -1:], z[:, :-1], z):
                design = sub[train]*root[:, None]
                a = np.linalg.solve(design @ design.T + np.eye(len(w)), (y[train]-mu)*root)
                predictions.append(mu + sub[test] @ design.T @ a)
            losses += freq[j]*np.abs(predictions-y[test]).mean(1)
        draws.append((losses[::2]-losses[1::2])/len(pos))
    report = index(OUT/"rho/retreino.csv", "base ampliado", 2)
    for k, (lo, mid, hi) in zip([("M0", "T"), ("B", "M3")], np.percentile(draws, [2.5, 50, 97.5], axis=0).T):
        check(report[k], p025=lo, mediana=mid, p975=hi)
    print("RHO · 2.000 reajustes com pesos no painel dirigido")


def clinic():
    study, = rows(MAN/"pioneer.csv")
    check(study, n=10, fst_corte=6, avaliados_tarefas=8, melhora_tarefas=4)
    limits = rows(OUT/"clinica/limites.csv")
    assert len(limits) == 3
    for missing, row in enumerate(limits):
        # Enumerar tabelas inteiras, sem criar indivíduos ou presumir perdas ao acaso.
        feasible = [(a, b) for a in range(7) for b in range(5) if a+b == 4+missing]
        diff = [100*(a/6-b/4) for a, b in feasible]
        check(row, melhoras_hipoteticas_entre_nao_avaliados=missing, total_tarefas=4+missing,
              ambos_min=min(feasible)[0], ambos_max=max(feasible)[0],
              diferenca_min_pp=round(min(diff), 4), diferenca_max_pp=round(max(diff), 4))
        assert min(diff) < 0 < max(diff)
    print("PIONEER · 3 cenários, ambos os sinais possíveis")


def energy(raw):
    folder = OUT/"energia"
    pred = index(folder/"previsoes.csv", "contraste modelo", 31)
    if raw:
        src = CACHE/"energia"
        for row in rows(MAN/"energia_fontes.csv"):
            if row["arquivo"].endswith(".xlsx"):
                assert hashlib.sha256((src/row["arquivo"]).read_bytes()).hexdigest() == row["sha256"]
        peaks = xlsx(src/"71185-fig5-data2.xlsx")
        published = xlsx(src/"71185-fig5-data1.xlsx")
        assert peaks["K8"] == published["H7"] == "NAD"
        assert peaks["K17"] == published["H33"] == "ATP"
        assert [peaks[c+"7"] for c in "LMNOPQRSTUVW"] == ["WT"]*6 + ["KO"]*6
        data = np.array([[float(peaks[c+row]) for c in "LMNOPQRSTUVW"] for row in ("8", "17")])
        ratios = data[:, 6:].mean(1)/data[:, :6].mean(1)
        # PCG64 avança pelos dois braços embrionários antes de P4.
        rng = np.random.default_rng(51024)
        for n in (3, 4):
            rng.integers(n, size=(10000, n))
        draws = [arm[:, rng.integers(6, size=(10000, 6))].mean(2) for arm in np.hsplit(data, 2)]
        nad, atp = draws[1]/draws[0]
        lo, hi = np.percentile(abs(atp-1)-abs(atp-nad), [2.5, 97.5])
        check(pred["P4", "Proporcional a NAD+"], ganho_q025_animais=lo, ganho_q975_animais=hi)
        relative = [np.mean([float(published[c+r]) for c in "IJKLMN"]) for r in ("7", "33")]
        for contrast, (nad, atp) in [("P4", ratios), ("P4 relativo", relative)]:
            check(pred[contrast, "Proporcional a NAD+"], previsto=nad, observado=atp,
                  ganho=abs(atp-1)-abs(nad-atp))
        print("Energia · P4, duas escalas e intervalo do ganho proporcional")
    gains = []
    groups = []
    for r in rows(folder/"marcadores.csv"):
        if r["grupo"] == "Control":
            continue
        a, b = float(r["arr3_por_100um"])/11.47, float(pred[r["grupo"], "Persistência"]["observado"])
        check(r, razao_arr3=a, razao_atp=b, erro_abs_constante=abs(1-a), erro_abs_atp=abs(b-a))
        gains.append(abs(1-a)-abs(b-a))
        groups.append(r["grupo"])
    assert len(gains) == 4
    print("Arr3 · ganho de ATP frente a 1, omitindo um braço por vez",
          {g: round(float(np.delete(gains, i).mean()), 5) for i, g in enumerate(groups)})


def rna():
    folder = OUT/"rna"
    for source, report in (("pseudobulk", "contrastes"), ("sox9_vim", "sox9_vim_contrastes")):
        bulk = defaultdict(dict)
        for r in rows(folder/f"{source}.csv"):
            if (r.get("classe", "Glia_de_Muller") == "Glia_de_Muller" and
                    r["gene"] == "CLRN1" and r["cpm"]):
                group = bulk[r.get("filtro", "principal"), r["grupo"]]
                assert r["unidade"] not in group
                assert int(r.get("celulas", r.get("n_sox9_vim"))) >= 20
                group[r["unidade"]] = 1e6*int(r["contagem"])/int(r["umi"])
        contrasts = [r for r in rows(folder/f"{report}.csv")
                     if r.get("classe", "Glia_de_Muller") == "Glia_de_Muller" and r["gene"] == "CLRN1"]
        assert len(contrasts) == (8 if source == "pseudobulk" else 4)
        for r in contrasts:
            filt = r.get("filtro", "principal")
            ref = "4.10" if r["estudo"] == "USH2A" else "healthy-1"
            x, y = (list(bulk[filt, g].values()) for g in (r["grupo"], ref))
            assert min(len(x), len(y)) >= 2 and min(median(x), median(y)) >= 1
            check(r, n_alt=len(x), n_ref=len(y), log2_razao=np.log2((1+median(x))/(1+median(y))))
            omitted = []
            for i in range(len(x)+len(y)):
                a = [v for j, v in enumerate(x) if i != j]
                b = [v for j, v in enumerate(y, len(x)) if i != j]
                if min(len(a), len(b)) >= 2 and min(median(a), median(b)) >= 1:
                    omitted.append(np.log2((1+median(a))/(1+median(b))))
            if source == "pseudobulk":
                check(r, minimo=min(omitted), maximo=max(omitted), omissoes_validas=len(omitted))
            else:
                print("CLRN1 · SOX9/VIM, omissões", r["grupo"], round(min(omitted), 4), round(max(omitted), 4))
    states = rows(folder/"estados.csv")
    contrasts = index(folder/"estados_contrastes.csv", "estudo filtro painel", 42)
    for row in contrasts.values():
        part = [r for r in states if all(r[k] == row[k] for k in ["estudo", "filtro", "painel"])]
        arm, ref = (np.mean([100*int(r["positivas"])/int(r["celulas"]) for r in part
                             if r["grupo"] == row[g]]) for g in ["grupo", "referencia"])
        check(row, exposto_pct=arm, controle_pct=ref, contraste_pp=arm-ref)
    print("RNA · CLRN1 a partir de contagens agregadas e estados por arquivo")


def raw_rna():
    """Contar glia e CLRN1 nos dois filtros, sem transportar registros de células."""
    import h5py
    from scipy.io import mmread
    from scipy.sparse import csr_matrix

    markers = ("NRL GNAT1 GNGT1 ARR3 GNAT2 GUCA1C RLBP1 GLUL SLC1A3 SNCG POU4F2 ISL1 "
               "VSX1 GRIK1 TRPM1 GAD1 GAD2 TFAP2A ONECUT1 ONECUT2 LHX1 VSX2 SOX2 MKI67").split()
    expected = {(r["unidade"], r["filtro"]): r for r in rows(OUT/"rna/pseudobulk.csv")
                if r["classe"] == "Glia_de_Muller" and r["gene"] == "CLRN1"}
    alternative = {r["unidade"]: r for r in rows(OUT/"rna/sox9_vim.csv") if r["gene"] == "CLRN1"}
    src = CACHE/"rna_ext"

    def verify(matrix, symbols, units, tags=None):
        mt = [i for i, gene in enumerate(symbols) if gene.startswith("MT-")]
        total = np.asarray(matrix.sum(1)).reshape(-1)
        ratio = np.asarray(matrix[:, mt].sum(1)).reshape(-1)/np.maximum(1, total)
        n = matrix.getnnz(axis=1)
        cols = [symbols.index(gene) for gene in markers + ["CLRN1", "SOX9", "VIM"]]
        for filt in ("principal", "estrito"):
            strict = filt == "estrito"
            if tags is not None:
                qc = (n >= 500) & (n <= 7000) & (total < 30000) & (ratio < .12)
                winner = tags.argmax(1)
                top = tags.max(1)
                second = np.partition(tags, -2)[:, -2]
                qc &= (top >= 30) & (second*(8 if strict else 4) <= top)
                qc &= tags.sum(1)*(75 if strict else 60) <= top*100
            else:
                winner = np.zeros(len(n))
                qc = (n >= (500 if strict else 200)) & (ratio <= (.05 if strict else .1))
            for j, unit in enumerate(units):
                keep = qc & (winner == j)
                counts = matrix[keep][:, cols].toarray().astype(float)
                lib = total[keep]
                expr = np.log1p(1e6*counts[:, :24]/lib[:, None]).reshape(-1, 8, 3)
                score = expr.mean(2)
                glia = (expr[:, 2].astype(bool).sum(1) >= 2)
                glia &= score[:, 2] >= 1+np.delete(score, 2, axis=1).max(1)
                if glia.sum() >= 20:
                    check(expected.pop((unit, filt)), celulas=glia.sum(), umi=lib[glia].sum(),
                          contagem=counts[glia, 24].sum())
                if not strict:
                    alt = counts[:, 25:].astype(bool).all(1)
                    check(alternative.pop(unit), n_sox9_vim=alt.sum(), umi=lib[alt].sum(),
                          contagem=counts[alt, 24].sum(), intersecao=(alt & glia).sum())

    for row in rows(MAN/"rna_fontes.csv"):
        if row["uso"] == "matriz" and row["estudo"] in {"GSE290344", "GSE337805"}:
            with (src/row["arquivo"]).open("rb") as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"]
    for path in sorted(src.glob("GSM98607*.h5")):
        with h5py.File(path) as f:
            m = f["matrix"]
            genes = m["features/name"].asstr()[:].tolist()
            assert set(m["features/feature_type"].asstr()[:]) == {"Gene Expression"}
            x = csr_matrix((m["data"][:], m["indices"][:], m["indptr"][:]), shape=m["shape"][:][::-1])
            verify(x, genes, [path.name.split("_")[0]])
    with gzip.open(src/"GSE290344_features.tsv.gz", "rt") as stream:
        fields = list(csv.reader(stream, delimiter="\t"))
    with gzip.open(src/"GSE290344_matrix.mtx.gz") as stream:
        x = mmread(stream).T.tocsr()
    x = x[x.getnnz(axis=1) >= 500]
    genes = [r[1] for r in fields if r[2] == "Gene Expression"]
    units = [r[1] for r in fields if r[2] == "Antibody Capture"]
    verify(x[:, :len(genes)], genes, units, x[:, len(genes):].toarray().astype(np.int64))
    assert not expected and not alternative
    print("RNA · 21 organoides, glia e CLRN1 a partir das matrizes")


def lysosomes():
    path = CACHE/"liso/GSE220155_RAW.tar"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == next(
        r["sha256"] for r in rows(MAN/"liso_fontes.csv") if r["artefato"] == path.name)
    tables = index(OUT/"liso/contrastes.csv", "minimo_nucleos pseudocontagem_cpm gene", 48)
    genes = sorted({k[-1] for k in tables})
    counts = {}
    with tarfile.open(path) as tar:
        for f in tar:
            if not f.name.endswith("_counts.csv.gz") or "geneactivity" in f.name:
                continue
            _, _, donor, region, _ = f.name.split("_")
            with gzip.open(tar.extractfile(f), "rt") as stream:
                names = next(csv.reader([next(stream)]))[4:]
                cols = [names.index(g) for g in genes]
                total, signal, n = 0, np.zeros(len(cols)), 0
                for line in stream:
                    values = np.fromstring(line.split(",", 4)[4], sep=",", dtype=np.int64)
                    assert len(values) == 36601
                    total += values.sum()
                    signal += values[cols]
                    n += 1
            counts[donor, region] = n, signal*1e6/total
    assert len(counts) == 8 and sum(n for n, _ in counts.values()) == 1707
    for (cut, pseudo, gene), row in tables.items():
        a, b = np.array([[counts[d, t][1][genes.index(gene)] for t in ("macula", "peripheral")]
                         for d in "1234" if min(counts[d, t][0] for t in ("macula", "peripheral")) >= int(cut)]).T
        check(row, pares=len(a), pares_deteccao_bilateral=sum((a>0) & (b>0)), pares_maior_macula=sum(a>b),
              pares_maior_periferia=sum(b>a), pares_iguais=sum(a == b),
              mediana_log2_macula_periferia=median(np.log2((a+float(pseudo))/(b+float(pseudo)))))
    print("EPR · 48 contrastes pareados a partir das matrizes de RNA")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Executar sem -O para preservar verificações")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fontes", action="store_true", help="Reabrir arquivos já presentes no cache local")
    parser.add_argument("--rna", action="store_true", help="Reabrir matrizes de organoides, requer até 6 GB de RAM")
    args = parser.parse_args()
    verify_rho(args.fontes)
    clinic()
    energy(args.fontes)
    rna()
    if args.fontes:
        lysosomes()
        repeat_fit()
    if args.rna:
        raw_rna()
