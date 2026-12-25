"""Insert the continuation of phase 5 into the original English dashboard."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dashboard import ROOT, pack, rows, template, html


def build():
    data = dict(pairs=rows('resultados/fase5_ext/rho/pares.csv'),
                met=rows('resultados/fase5_ext/rho/desempenho.csv'),
                pathways=rows('docs/fase5/continuidade/MECANISMOS.csv'),
                states=rows('docs/fase5/continuidade/ESTADO_FINAL.csv'))
    section = template('phase5_ext/dashboard.html').replace('__NEW__', pack(data))
    prior = (ROOT / 'Dashboard.html').read_text(encoding='utf8')
    if prior != html():
        raise ValueError('Regenerate Dashboard.html before inserting the extension.')
    anchor = '<details id="phase5">'
    assert prior.count(anchor) == 1
    new = prior.replace(anchor, section + anchor)
    assert new.replace(section, '') == prior
    (ROOT / 'Dashboard-phase5.html').write_text(new, encoding='utf8')


if __name__ == '__main__':
    build()
