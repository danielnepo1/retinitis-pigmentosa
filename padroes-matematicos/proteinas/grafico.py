"""Gráfico SVG estático a partir de estimativas e intervalos publicados na análise."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def render():
    with (BASE/'validacao.csv').open() as f:
        trama = [r for r in csv.DictReader(f) if r['ic025']]
    with (BASE/'energia.csv').open() as f:
        energia = list(csv.DictReader(f))
    def point(x):
        return round(470 + 2200*float(x), 2)
    def num(x):
        return format(float(x),'+.3f').replace('.',',').replace('-','−')
    lines = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 965 366" role="img" aria-labelledby="title desc">
<title id="title">O modelo ampliado prevê melhor?</title>
<desc id="desc">Os quatro intervalos de confiança de 95% do ganho de correlação atravessam zero. Duas comparações de tráfego e duas de resposta à presença de retinal.</desc>
<rect width="965" height="366" rx="10" fill="#f4f8f7"/>
<g font-family="DejaVu Sans, sans-serif" fill="#173345">
<text x="24" y="37" font-size="22" font-weight="bold">O modelo ampliado prevê melhor?</text>
<text x="24" y="65" font-size="16">Variação da correlação de Spearman com IC de 95% por posição</text>
<text x="24" y="101" font-size="15" font-weight="bold" fill="#05574e">Tráfego com informação estrutural adicional</text>
<text x="24" y="208" font-size="15" font-weight="bold" fill="#814516">Resposta com estimativa de energia adicional</text>
<text x="755" y="100" font-size="14" font-weight="bold">Mudança [IC de 95%]</text>''']
    for x, label in [(-.08,'−0,08'),(-.04,'−0,04'),(0,'0'),(.04,'+0,04'),(.08,'+0,08'),(.12,'+0,12')]:
        color = '#6d7e8b' if not x else '#c5d6d7'
        for y in (110,217):
            lines.append(f'<path d="M{point(x)} {y}v72" stroke="{color}" stroke-width="1.5"/>')
        lines.append(f'<text x="{point(x)}" y="311" text-anchor="middle" font-size="14">{label}</text>')
    for d,y in zip(trama+energia,[131,167,238,274]):
        color='#097164' if 'estrutura' in d else '#984d1b'
        caption=(d.get('estrutura') or d['segmento'])+' · '+d['n_trocas']+' trocas'
        est,lo,hi = d['delta_rho'],d['ic025'],d['ic975']
        interval = f'{num(est)} [{num(lo)} a {num(hi)}]'
        lines.extend([f'<text x="24" y="{y+5}" font-size="16">{caption}</text>',
                      f'<path d="M{point(lo)} {y}H{point(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>',
                      f'<circle cx="{point(est)}" cy="{y}" r="7" fill="{color}" stroke="white" stroke-width="1"/>',
                      f'<text x="755" y="{y+5}" font-size="14">{interval}</text>'])
    lines.append('''<text x="24" y="344" font-size="15">As quatro estimativas são incertas. Cada intervalo inclui a possibilidade de ganho zero.</text>
</g></svg>
''')
    return '\n'.join(lines)


if __name__=='__main__':
    (BASE/'intervalos.svg').write_text(render())
