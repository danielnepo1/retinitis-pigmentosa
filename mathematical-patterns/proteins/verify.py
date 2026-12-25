"""Check the offline rhodopsin clipping with the default Python library."""
import csv
import json
import math
from xml.etree import ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open() as source:
        return list(csv.DictReader(source))


def check():
    summary = json.loads((ROOT/'summary.json').read_text())
    regions = read('regions.csv')
    assert len(regions)==4
    for key in ['n_substitutions','n_positions','below_070','below_050','both_methods']:
        assert sum(int(r[key]) for r in regions[:-1]) == int(regions[-1][key])
    assert int(regions[-1]['n_substitutions']) == summary['substitutions'] == 19*summary['positions'] == 6612
    assert int(regions[-1]['both_methods']) == summary['both_methods'] == 6340
    mean = sum(int(r['n_substitutions'])*float(r['mean_trafficking']) for r in regions[:-1])/summary['substitutions']
    assert math.isclose(mean,float(regions[-1]['mean_trafficking']),abs_tol=1e-7)
    control = read('controls.csv')
    for row in control:
        assert int(row['n'])==int(row['below_070'])+int(row['a_from_070'])
    assert int(control[0]['a_from_070'])==summary['clinvar_p_score_ge_070']==40
    assert int(control[0]['n'])==summary['clinvar_p']==115
    assert int(control[1]['below_070'])==0 and int(control[1]['n'])==7
    assert summary['external_substitutions']==119 and round(summary['cross_study_log10_pearson'],2)==.97
    assert summary['stress_n']==38 and summary['stress_trafficking_rho']<0

    for file in ('contacts.csv','segments.csv'):
        data=read(file)
        tests=[r for r in data if int(r['permutations'])>0]
        assert len(tests)==4 and len(set((r['structure'],r['metric']) for r in tests))==4
        assert all(not r['q_bh'] and not r['p_bilateral'] for r in data if r not in tests)
        prev=1.
        for i,r in reversed(list(enumerate(sorted(tests,key=lambda t:float(t['p_bilateral'])),1))):
            assert int(r['permutations'])==100_000 and int(r['positions_permutable'])<=int(r['positions'])
            p,q = float(r['p_bilateral']),float(r['q_bh'])
            prev=min(prev,p*len(tests)/i)
            assert 0<p<=q<=1 and math.isclose(q,prev,abs_tol=3e-8)
            if r['metric'].startswith('I de Moran'):
                assert (q<.05)==(file=='contacts.csv')
    validation=read('validation.csv')
    energy=read('energy.csv')
    assert len(validation)==4 and sum(int(e['n_substitutions']) for e in energy)==660
    for r in validation+energy:
        delta=float(r.get('rho_structure') or r['rho_plus_energy'])-float(r['rho_base'])
        assert math.isclose(delta,float(r['delta_rho']),abs_tol=2e-8)
        if r['ic025']:
            assert float(r['ic025'])<0<float(r['ic975'])
    svg = ElementTree.parse(ROOT/'intervals.svg')
    assert len(svg.findall('.//{http://www.w3.org/2000/svg}circle')) == 4
    print('OK · RHO, 6,612 substitutions, two geometries, conditional tests, validations and controls.')


if __name__=='__main__':
    check()
