"""Verifica o recorte da rodopsina offline com a biblioteca padrão do Python."""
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
    summary = json.loads((ROOT/'resumo.json').read_text())
    regions = read('regioes.csv')
    assert len(regions)==4
    for key in ['n_trocas','n_posicoes','abaixo_070','abaixo_050','ambos_metodos']:
        assert sum(int(r[key]) for r in regions[:-1]) == int(regions[-1][key])
    assert int(regions[-1]['n_trocas']) == summary['trocas'] == 19*summary['posicoes'] == 6612
    assert int(regions[-1]['ambos_metodos']) == summary['duas_medidas'] == 6340
    mean = sum(int(r['n_trocas'])*float(r['media_trafego']) for r in regions[:-1])/summary['trocas']
    assert math.isclose(mean,float(regions[-1]['media_trafego']),abs_tol=1e-7)
    control = read('controles.csv')
    for row in control:
        assert int(row['n'])==int(row['abaixo_070'])+int(row['a_partir_070'])
    assert int(control[0]['a_partir_070'])==summary['clinvar_p_com_escore_ge_070']==40
    assert int(control[0]['n'])==summary['clinvar_p']==115
    assert int(control[1]['abaixo_070'])==0 and int(control[1]['n'])==7
    assert summary['trocas_externas']==119 and round(summary['pearson_log10_entre_estudos'],2)==.97
    assert summary['n_estresse']==38 and summary['rho_estresse_trafego']<0

    for file in ('contatos.csv','segmentos.csv'):
        data=read(file)
        tests=[r for r in data if int(r['permutacoes'])>0]
        assert len(tests)==4 and len(set((r['estrutura'],r['metrica']) for r in tests))==4
        assert all(not r['q_bh'] and not r['p_bilateral'] for r in data if r not in tests)
        prev=1.
        for i,r in reversed(list(enumerate(sorted(tests,key=lambda t:float(t['p_bilateral'])),1))):
            assert int(r['permutacoes'])==100_000 and int(r['posicoes_permutaveis'])<=int(r['posicoes'])
            p,q = float(r['p_bilateral']),float(r['q_bh'])
            prev=min(prev,p*len(tests)/i)
            assert 0<p<=q<=1 and math.isclose(q,prev,abs_tol=3e-8)
            if r['metrica'].startswith('I de Moran'):
                assert (q<.05)==(file=='contatos.csv')
    validation=read('validacao.csv')
    energy=read('energia.csv')
    assert len(validation)==4 and sum(int(e['n_trocas']) for e in energy)==660
    for r in validation+energy:
        delta=float(r.get('rho_estrutura') or r['rho_mais_energia'])-float(r['rho_base'])
        assert math.isclose(delta,float(r['delta_rho']),abs_tol=2e-8)
        if r['ic025']:
            assert float(r['ic025'])<0<float(r['ic975'])
    svg = ElementTree.parse(ROOT/'intervalos.svg')
    assert len(svg.findall('.//{http://www.w3.org/2000/svg}circle')) == 4
    print('OK · RHO, 6.612 trocas, duas geometrias, testes condicionais, validações e controles.')


if __name__=='__main__':
    check()
