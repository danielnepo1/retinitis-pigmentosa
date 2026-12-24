"""Gera edição portátil preservando o documento anterior integralmente."""
import json
from pathlib import Path
from inventario import read, ROOT, D

OUT = ROOT/'resultados/fase5_ext/rho'


def build():
    data = dict(pares=read(OUT/'pares.csv'),met=read(OUT/'desempenho.csv'),
                rotas=read(D/'MECANISMOS.csv'),estados=read(D/'ESTADO_FINAL.csv'))
    raw = json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    section = Path(__file__).with_suffix('.html').read_text().replace('__NOVOS__',raw)
    prior = (ROOT/'Painel.html').read_text()
    anchor = '<details id="fase5">'
    assert prior.count(anchor)==1
    new = prior.replace(anchor,section + anchor)
    assert new.replace(section,'')==prior
    (ROOT/'Painel-fase5.html').write_text(new)


if __name__ == '__main__':
    build()
