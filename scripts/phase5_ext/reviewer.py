"""Offline cross-checks for the extension. No analysis modules imported or data written."""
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
OUT = ROOT / 'results/phase5_ext'
MAN = ROOT / 'manifests/phase5_ext'
CACHE = ROOT.parent / "scratch"
DIRECT = "directed"
# Historical identifiers retained by the colony, energy and RNA tables.
EMPTY_VECTOR = "VETOR"
RELATIVE_P4 = "P4 relativo"
MULLER_GLIA = "Glia_de_Muller"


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
    """First sheet, cell references and cached values."""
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
    assert set(int(r['line']) for r in directed.values()) == set(range(5, 41)) - {16, 38}
    for (k,), row in directed.items():
        i = row['line']
        assert sheet["D"+i] == k and sheet["C"+i] == k[1:-1]
        check(row, dark_UA=float(sheet["E"+i]), light_UA=float(sheet["F"+i]),
              response=float(sheet["G"+i]), semi_IC95=float(sheet["H"+i]))
    path = ROOT.parent / "rhocache/supplementary-table-1.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "36f6ea2982859321057e3d595cb6eb86a6e23d3d33dad318b8ab4f715fff9be9")
    raw = {r["protein"]: r for r in rows(path) if r["consequence"] == "missense"}
    assert len(raw) == 6612
    for (k,), row in manian.items():
        check(row, T=float(raw[k]["composite_score"]), EP=float(raw[k]["composite_SE"]),
              delta_YC001=float(raw[k]["YC-001 minus Vehicle"]))
    print('Sources · S2, 34 substitutions and Manian, 57 entries')


def panels(directed):
    result = {DIRECT: {k: float(r['response']) for (k,), r in directed.items()}}
    grouped = defaultdict(list)
    for r in index(MAN/'rho_colonies.csv', "table colony", 41).values():
        if r['substitution'] not in {"I256L", "G106R"}:
            grouped[r['table'], r['substitution']].append(float(r['signal']))
    for panel in ("colonies", "colonies without background"):
        data = defaultdict(list)
        for (table, k), readings in grouped.items():
            if k in {"WT", EMPTY_VECTOR}:
                continue
            blank = 0 if panel == "colonies" else median(grouped[table, EMPTY_VECTOR])
            data[k].append((median(readings)-blank)/(median(grouped[table, "WT"])-blank))
        result[panel] = {k: median(v) for k, v in data.items()}
    return result


def position(k):
    return int(k[1:-1])


def segment(k):
    ends = [36, 61, 73, 96, 110, 133, 152, 173, 202, 224, 252, 274, 284, 309, 348]
    return next(i for i, end in enumerate(ends, 1) if position(k) <= end)


def covariates(k, ref):
    # Identity encoding, with independent column order.
    aa = "ACDEFGHIKLMNPQRSTVWY"
    region = [0, 1, 2, 1][(segment(k)-1) % 4]
    return ([k[-1] == a for a in aa] + [k[0] == a for a in aa] +
            [region == i for i in range(3)] + [position(k)/348] +
            [float(ref[k,][field]) for field in ('load_abs', "grantham", 'hydro_abs')])


def fit(x, y, test):
    """Dual ridge regression with training inputs separated from test inputs."""
    avg, sd = x.mean(0), x.std(0)
    sd[sd < 1e-8] = 1
    train = (x-avg)/sd
    alpha = np.linalg.solve(train @ train.T + np.eye(len(x)), y-y.mean())
    return y.mean() + ((test-avg)/sd @ train.T) @ alpha


def verify_rho(raw):
    directed = index(MAN/'rho_s2.csv', 'substitution', 34)
    manian = index(MAN/'rho_manian.csv', 'substitution', 57)
    if raw:
        sources(directed, manian)
    ref = index(ROOT/'results/phase4/rho/matrix.csv', 'substitution', 6612)
    outputs = OUT/"rho"
    pairs = index(outputs/'pairs.csv', "dashboard substitution", 80)
    gains = index(outputs/'gains.csv', "dashboard split base expanded", 32)
    perf = index(outputs/'performance.csv', "dashboard split model", 32)
    preds = index(outputs/'predictions.csv', "dashboard split model substitution", 800)
    summary = index(outputs/'agreement.csv', 'dashboard', 3)
    margins = index(outputs/'margins.csv', 'substitution', 34)
    panel = panels(directed)
    known = set(map(position, panel[DIRECT]))

    for name, targets in panel.items():
        keys = sorted(targets, key=position)
        t = np.array([float(manian[k,]["T"]) for k in keys])
        y = np.array([targets[k] for k in keys])
        for k, traffic, response in zip(keys, t, y, strict=True):
            check(pairs[name, k], T=traffic, response=response, segment=segment(k), position=position(k))
            if name == DIRECT:
                lower = traffic - 1.96 * float(manian[k,]["EP"])
                upper = response + float(directed[k,]["semi_IC95"])
                top = traffic + 1.96 * float(manian[k,]["EP"])
                bottom = response - float(directed[k,]["semi_IC95"])
                check(margins[k,], t_minus=lower, t_plus=top, signal_minus=bottom, signal_plus=upper,
                      discordance_margins=int(lower >= .7 > upper or bottom >= .7 > top))
        rho = np.corrcoef(rankdata(y), rankdata(t))[0, 1]
        quadrants = np.bincount(2*(t >= .7)+(y >= .7), minlength=4)
        check(summary[name,], spearman=rho, T0_signal0=quadrants[0], T0_signal1=quadrants[1],
              T1_signal0=quadrants[2], T1_signal1=quadrants[3])

        for mode in ("position", 'segment', "transfer"):
            external = mode == "transfer"
            if external and name == DIRECT:
                continue
            test = [k for k in keys if not external or position(k) not in known]
            train = list(panel[DIRECT]) if external else test
            group = segment if mode == 'segment' else position
            pos = np.array(list(map(position, test)))
            groups = np.array(list(map(group, test)))
            if external:
                assert known & set(map(position, keys)) == {15, 164, 299}
                assert len(test) == 20 and not known.intersection(pos)
                if name == "colonies":
                    print('Transfer · T < 0.70 in the test',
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
                predicted['median'][held] = np.median(r)
                for m, x in [("T", f), ("B", b), ("M3", np.c_[b, f])]:
                    predicted[m][held] = fit(x[:len(r)], r, x[len(r):])

            unique = np.unique(pos)
            n = len(unique)
            indices = np.random.default_rng(4701).choice(n, (10000, n))
            losses = {}
            for model, estimate in predicted.items():
                err = np.abs(observed-estimate)
                losses[model] = np.array([err[pos == p].mean() for p in unique])
                if model == 'median':
                    continue
                for i, k in enumerate(test):
                    check(preds[name, mode, model, k], observed=observed[i], predicted=estimate[i])
                lo, hi = np.percentile(losses[model][indices].mean(1), [2.5, 97.5])
                rmse = np.sqrt(np.mean([np.mean(err[pos == p]**2) for p in unique]))
                rho = np.corrcoef(rankdata(observed), rankdata(estimate))[0, 1] if np.ptp(estimate) else ""
                check(perf[name, mode, model], mae=losses[model].mean(), positions=n, li95=lo, ls95=hi,
                      n=len(test), folds=len(folds), rmse=rmse, spearman=rho)
            for a, b in (("B", "M3"), ("M0", "M3"), ("M0", "T"), ("T", "M3")):
                d = losses[a] - losses[b]
                lo, hi = np.percentile(d[indices].mean(1), [2.5, 97.5])
                check(gains[name, mode, a, b], gain_mae=d.mean(), li95=lo, ls95=hi)
            print(name, mode, "MAE", {m: round(float(v.mean()), 5) for m, v in losses.items()})
    print('RHO · 800 predictions, 32 performance rows and 32 contrasts with percentile limits')


def repeat_fit():
    """Refit the directed panel using multiplicities as weights without duplicating rows."""
    d = rows(MAN/'rho_s2.csv')
    ref = index(ROOT/'results/phase4/rho/matrix.csv', 'substitution', 6612)
    y = np.array([float(r['response']) for r in d])
    pos, p = np.unique([position(r['substitution']) for r in d], return_inverse=True)
    x = np.array([covariates(r['substitution'], ref)+[float(ref[r['substitution'],]["Manian_T"])] for r in d])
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
    report = index(OUT/"rho/refitting.csv", "base expanded", 2)
    for k, (lo, mid, hi) in zip([("M0", "T"), ("B", "M3")], np.percentile(draws, [2.5, 50, 97.5], axis=0).T):
        check(report[k], p025=lo, median=mid, p975=hi)
    print('RHO · 2,000 weighted refits on the directed panel')


def clinic():
    study, = rows(MAN/'pioneer.csv')
    check(study, n=10, fst_cutoff=6, evaluated_tasks=8, improvement_tasks=4)
    limits = rows(OUT/"clinical/limits.csv")
    assert len(limits) == 3
    for missing, row in enumerate(limits):
        # Enumerate entire tables without creating individuals or assuming random losses.
        feasible = [(a, b) for a in range(7) for b in range(5) if a+b == 4+missing]
        diff = [100*(a/6-b/4) for a, b in feasible]
        check(row, improvements_hypothetical_between_no_evaluated=missing, total_tasks=4+missing,
              both_min=min(feasible)[0], both_max=max(feasible)[0],
              difference_min_pp=round(min(diff), 4), difference_max_pp=round(max(diff), 4))
        assert min(diff) < 0 < max(diff)
    print('PIONEER · 3 scenarios, both directions of effect remain possible')


def energy(raw):
    folder = OUT/'energy'
    pred = index(folder/'predictions.csv', "contrast model", 31)
    if raw:
        src = CACHE / "energy"
        if not src.exists() and (CACHE / "energia").is_dir():
            # Earlier Phase 5 downloads use the original cache directory.
            src = CACHE / "energia"
        for row in rows(MAN/'energy_sources.csv'):
            if row['file'].endswith(".xlsx"):
                assert hashlib.sha256((src/row['file']).read_bytes()).hexdigest() == row["sha256"]
        peaks = xlsx(src/"71185-fig5-data2.xlsx")
        published = xlsx(src/"71185-fig5-data1.xlsx")
        assert peaks["K8"] == published["H7"] == "NAD"
        assert peaks["K17"] == published["H33"] == "ATP"
        assert [peaks[c+"7"] for c in "LMNOPQRSTUVW"] == ["WT"]*6 + ["KO"]*6
        data = np.array([[float(peaks[c+row]) for c in "LMNOPQRSTUVW"] for row in ("8", "17")])
        ratios = data[:, 6:].mean(1)/data[:, :6].mean(1)
        # PCG64 advances through the two embryonic arms before P4.
        rng = np.random.default_rng(51024)
        for n in (3, 4):
            rng.integers(n, size=(10000, n))
        draws = [arm[:, rng.integers(6, size=(10000, 6))].mean(2) for arm in np.hsplit(data, 2)]
        nad, atp = draws[1]/draws[0]
        lo, hi = np.percentile(abs(atp-1)-abs(atp-nad), [2.5, 97.5])
        check(pred["P4", "Proportional to NAD+"], gain_q025_animals=lo, gain_q975_animals=hi)
        relative = [np.mean([float(published[c+r]) for c in "IJKLMN"]) for r in ("7", "33")]
        for contrast, (nad, atp) in [("P4", ratios), (RELATIVE_P4, relative)]:
            check(pred[contrast, "Proportional to NAD+"], predicted=nad, observed=atp,
                  gain=abs(atp-1)-abs(nad-atp))
        print('Energy · P4, two scales and proportional gain interval')
    gains = []
    groups = []
    for r in rows(folder/'markers.csv'):
        if r['group'] == "Control":
            continue
        a, b = float(r['arr3_by_100um'])/11.47, float(pred[r['group'], "Persistence"]['observed'])
        check(r, ratio_arr3=a, ratio_atp=b, error_abs_constant=abs(1-a), error_abs_atp=abs(b-a))
        gains.append(abs(1-a)-abs(b-a))
        groups.append(r['group'])
    assert len(gains) == 4
    print('Arr3 · ATP gain against 1, omitting one arm at a time',
          {g: round(float(np.delete(gains, i).mean()), 5) for i, g in enumerate(groups)})


def rna():
    folder = OUT/"rna"
    for source, report in (("pseudobulk", "contrasts"), ("sox9_vim", "sox9_vim_contrasts")):
        bulk = defaultdict(dict)
        for r in rows(folder/f"{source}.csv"):
            if (r.get('class', MULLER_GLIA) == MULLER_GLIA and
                    r["gene"] == "CLRN1" and r["cpm"]):
                group = bulk[r.get('filter', 'primary'), r['group']]
                assert r['unit'] not in group
                assert int(r.get('cells', r.get("n_sox9_vim"))) >= 20
                group[r['unit']] = 1e6*int(r['count'])/int(r["umi"])
        contrasts = [r for r in rows(folder/f"{report}.csv")
                     if r.get('class', MULLER_GLIA) == MULLER_GLIA and r["gene"] == "CLRN1"]
        assert len(contrasts) == (8 if source == "pseudobulk" else 4)
        for r in contrasts:
            filt = r.get('filter', 'primary')
            ref = "4.10" if r['study'] == "USH2A" else "healthy-1"
            x, y = (list(bulk[filt, g].values()) for g in (r['group'], ref))
            assert min(len(x), len(y)) >= 2 and min(median(x), median(y)) >= 1
            check(r, n_alt=len(x), n_ref=len(y), log2_ratio=np.log2((1+median(x))/(1+median(y))))
            omitted = []
            for i in range(len(x)+len(y)):
                a = [v for j, v in enumerate(x) if i != j]
                b = [v for j, v in enumerate(y, len(x)) if i != j]
                if min(len(a), len(b)) >= 2 and min(median(a), median(b)) >= 1:
                    omitted.append(np.log2((1+median(a))/(1+median(b))))
            if source == "pseudobulk":
                check(r, minimum=min(omitted), maximum=max(omitted), omissions_valid=len(omitted))
            else:
                print('CLRN1 · SOX9/VIM, omissions', r['group'], round(min(omitted), 4), round(max(omitted), 4))
    states = rows(folder/'states.csv')
    contrasts = index(folder/'states_contrasts.csv', "study filter dashboard", 42)
    for row in contrasts.values():
        part = [r for r in states if all(r[k] == row[k] for k in ['study', 'filter', 'dashboard'])]
        arm, ref = (np.mean([100*int(r['positive'])/int(r['cells']) for r in part
                             if r['group'] == row[g]]) for g in ['group', 'reference'])
        check(row, exposed_pct=arm, control_pct=ref, contrast_pp=arm-ref)
    print('RNA · CLRN1 from aggregate counts and states per file')


def raw_rna():
    """Count glia and CLRN1 under both filters without retaining individual cell records."""
    import h5py
    from scipy.io import mmread
    from scipy.sparse import csr_matrix

    markers = ("NRL GNAT1 GNGT1 ARR3 GNAT2 GUCA1C RLBP1 GLUL SLC1A3 SNCG POU4F2 ISL1 "
               "VSX1 GRIK1 TRPM1 GAD1 GAD2 TFAP2A ONECUT1 ONECUT2 LHX1 VSX2 SOX2 MKI67").split()
    expected = {(r['unit'], r['filter']): r for r in rows(OUT/"rna/pseudobulk.csv")
                if r['class'] == MULLER_GLIA and r["gene"] == "CLRN1"}
    alternative = {r['unit']: r for r in rows(OUT/"rna/sox9_vim.csv") if r["gene"] == "CLRN1"}
    src = CACHE/"rna_ext"

    def verify(matrix, symbols, units, tags=None):
        mt = [i for i, gene in enumerate(symbols) if gene.startswith("MT-")]
        total = np.asarray(matrix.sum(1)).reshape(-1)
        ratio = np.asarray(matrix[:, mt].sum(1)).reshape(-1)/np.maximum(1, total)
        n = matrix.getnnz(axis=1)
        cols = [symbols.index(gene) for gene in markers + ["CLRN1", "SOX9", "VIM"]]
        for filt in ('primary', 'strict'):
            strict = filt == 'strict'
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
                    check(expected.pop((unit, filt)), cells=glia.sum(), umi=lib[glia].sum(),
                          count=counts[glia, 24].sum())
                if not strict:
                    alt = counts[:, 25:].astype(bool).all(1)
                    check(alternative.pop(unit), n_sox9_vim=alt.sum(), umi=lib[alt].sum(),
                          count=counts[alt, 24].sum(), intersection=(alt & glia).sum())

    for row in rows(MAN/'rna_sources.csv'):
        if row['use'] == 'matrix' and row['study'] in {"GSE290344", "GSE337805"}:
            with (src/row['file']).open("rb") as stream:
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
    print('RNA · 21 organoids, glia and CLRN1 from matrices')


def lysosomes():
    path = CACHE/"liso/GSE220155_RAW.tar"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == next(
        r["sha256"] for r in rows(MAN/'lysosome_sources.csv') if r['artifact'] == path.name)
    tables = index(OUT/"lysosome/contrasts.csv", "minimum_nuclei pseudocount_cpm gene", 48)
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
        check(row, pairs=len(a), pairs_detection_bilateral=sum((a>0) & (b>0)), pairs_greater_macula=sum(a>b),
              pairs_greater_periphery=sum(b>a), pairs_equal=sum(a == b),
              median_log2_macula_periphery=median(np.log2((a+float(pseudo))/(b+float(pseudo)))))
    print('RPE · 48 paired contrasts from RNA matrices')


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to preserve checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', action="store_true", help="Reopen files already present in local cache")
    parser.add_argument("--rna", action="store_true", help="Reopen organoid matrices, requires up to 6 GB of RAM")
    args = parser.parse_args()
    verify_rho(args.sources)
    clinic()
    energy(args.sources)
    rna()
    if args.sources:
        lysosomes()
        repeat_fit()
    if args.rna:
        raw_rna()
