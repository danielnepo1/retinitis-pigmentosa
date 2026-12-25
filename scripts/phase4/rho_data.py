"""Human RHO. Reuses the sources and checks of Phase 3, without changing your tables."""
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np

BASE = Path(__file__).resolve().parents[2]
PROT = BASE / 'mathematical-patterns/proteins'
OUT = BASE / 'results/phase4/rho'
SPEC = importlib.util.spec_from_file_location('proteinas_fase3', PROT / 'rho.py')
old = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(old)
CACHE = old.CACHE
LETTERS = {k.title(): v for k, v in old.ABBR.items()}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t' if path.suffix == '.tsv' else ','))


def write(path, rows):
    rows = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 9) if isinstance(v, (float, np.floating))
                             else v for k, v in row.items()})


def variant(token, sequence):
    """Short canonical form, refuses waste, prefixes and ambiguous positions."""
    token = token.strip().removeprefix('p.')
    if token.startswith('(') and token.endswith(')'):
        token = token[1:-1]
    m = re.fullmatch(r'([A-Z](?:[a-z]{2})?)([1-9][0-9]*)([A-Z](?:[a-z]{2})?)', token)
    if not m:
        raise ValueError(f'Não é missense simples: {token}')
    a, pos, b = m.groups()
    if len(a) != len(b):
        raise ValueError(token)
    a, b = LETTERS.get(a, a), LETTERS.get(b, b)
    if a == b or len(b) != 1 or b not in old.AA or int(pos) > len(sequence) or sequence[int(pos)-1] != a:
        raise ValueError(f'Troca incompatível com P08100: {token}')
    return a + pos + b


def collapse(pairs, sequence):
    result = {}
    for token, raw in pairs:
        key = variant(token, sequence)
        if raw is None or raw in ('', 'NA'):
            continue
        value = float(raw)
        if not math.isfinite(value) or result.setdefault(key, value) != value:
            raise ValueError(f'Valor não finito ou duplicata conflitante: {key}')
    return result


def background(ids, positions, traffic, excluded):
    # No change of target assay enter the bottom of any position.
    keep = np.array([i not in excluded for i in ids])
    n = np.bincount(positions[keep], minlength=max(positions)+1)
    s = np.bincount(positions[keep], weights=traffic[keep], minlength=len(n))
    return np.divide(s, n, out=np.full_like(s, np.nan), where=n > 0)[positions], n[positions]


def verified_inputs():
    if not __debug__:
        raise RuntimeError("The necessary assertions for Phase 3 controls")
    old.read_input()
    ref = next(r for r in read(BASE / 'mutation-atlas/uniprot.csv') if r['gene'] == 'RHO')
    path = CACHE / 'P08100.json'
    if not path.exists():
        with urlopen(ref['url'], timeout=45) as stream:
            data = stream.read()
        if hashlib.sha256(data).hexdigest() != ref['sha256']:
            raise ValueError("Recover original cache from P08100 v250")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != ref['sha256']:
        raise ValueError("Incorrect P08100 Hash")
    doc = json.loads(path.read_bytes())
    assert doc['primaryAccession'] == 'P08100' and doc['entryAudit']['entryVersion'] == 250
    assert doc['entryAudit']['sequenceVersion'] == 1
    return doc['sequence']['value']


def matrix():
    seq = verified_inputs()
    protein, wt, alt, t, apo, table, both = old.scores()
    assert seq == protein and len(seq) == 348
    ids = [variant(r['HGVSP'], seq) for r in table]
    assert ids == [r['protein'] for r in table]
    pos = np.array([int(k[1:-1]) for k in ids])
    raw = read(CACHE / 'Roushar_McKee_2022.csv')
    col = next(k for k in raw[0] if '(Apo) Mean' in k)
    rejected = {'del N73', 'del I255', 'del C264', 'T160T'}
    surface = collapse(((r['Mutation'], r[col]) for r in raw if r['Mutation'] not in rejected), seq)
    assert len(raw) == 123 and len(surface) == 119 and min(surface.values()) > 0
    assert all(surface[k] == y for k, y in zip(ids, apo) if np.isfinite(y))
    stress = collapse(((r['wt_aa'], r['log2_normalized_ERstress']) for r in
                       read(CACHE / 'DMS_er_stress_basal_model_results_Fig4.tsv')), seq)
    pdf = [line.split() for line in old.pdf_lines('McKee.pdf')
           if re.match(r'^\s*[A-Z]\s+[0-9]+\s+[A-Z]\s', line)]
    assert len(pdf) == 700 and all(len(r) == 10 for r in pdf)
    ratio = collapse(((''.join(r[:3]), r[3]) for r in pdf if r[0] != r[2]), seq)
    assert len(stress) == 38 and len(ratio) == 660
    back, count = background(ids, pos, t, surface)
    assert np.isfinite(back[np.isfinite(apo)]).all()
    valid, edges = old.graph(seq, '5W0P.pdb')
    contacts = np.full(len(seq), np.nan)
    contacts[valid] = edges.sum(axis=1)
    grantham, hydro, charge = old.chemistry()
    chem = np.column_stack([grantham[wt, alt], abs(hydro[wt]-hydro[alt]), abs(charge[wt]-charge[alt])])
    annotations = read(BASE / 'findings/rho_pairs.csv')
    selected = {int(r['position']) for r in annotations}
    assert all(variant(r['substitution'], seq) == r['substitution'] and
               abs(t[ids.index(r['substitution'])] - float(r['trafficking'])) < 1e-8 for r in annotations)

    def aligned(values):
        return np.array([values.get(k, np.nan) for k in ids])

    targets = dict(Manian=t, Roushar=np.log10(apo), McKee=aligned(ratio), Estresse=aligned(stress))
    seg = old.REGIONS[pos-1] + 1
    topology = old.TYPES[pos-1]
    m1 = np.column_stack([np.eye(20)[wt], np.eye(3)[np.unique(topology, return_inverse=True)[1]], pos/348])
    substitutions = np.column_stack([np.eye(20)[alt], chem])
    m2 = np.column_stack([np.eye(20)[wt], substitutions])
    base = np.column_stack([m1, substitutions])
    designs = dict(M0=np.empty((len(t), 0)), M1=m1, M2=m2, B=base, M3=np.c_[base, t],
                   F=np.c_[base, back], D=np.c_[base, t-back], S=np.c_[base, back, t-back],
                   M4=np.c_[base, t, contacts[pos-1]])

    def cell(x):
        return x if np.isfinite(x) else ''

    # Derived table. People's IDs and clinical frequencies are not model entries.
    write(OUT / 'matrix.csv', (
        dict(substitution=k, position=p, segment=seg[i], region=topology[i], grantham=chem[i, 0],
             hydro_abs=chem[i, 1], load_abs=chem[i, 2], contacts_5W0P=cell(contacts[p-1]),
             Manian_T=t[i], two_methods=int(both[i]), background_without_Roushar=back[i],
             n_background=count[i], deviation=t[i]-back[i], Roushar_log10=cell(targets['Roushar'][i]),
             McKee_ratio=cell(targets['McKee'][i]), ER_log2=cell(targets['Estresse'][i]),
             profile_signaling='inconclusivo')
        for i, (k, p) in enumerate(zip(ids, pos))))
    return np.array(ids), pos, seg, both, np.isin(pos, list(selected)), targets, designs
