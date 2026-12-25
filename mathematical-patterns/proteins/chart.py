'Static SVG showing estimates and intervals reported in the analysis.'
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def render():
    with (BASE/'validation.csv').open() as f:
        validation = [r for r in csv.DictReader(f) if r['ic025']]
    with (BASE/'energy.csv').open() as f:
        energy = list(csv.DictReader(f))
    def point(x):
        return round(470 + 2200*float(x), 2)
    def num(x):
        return format(float(x),'+.3f').replace('-','−')
    lines = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 965 366" role="img" aria-labelledby="title desc">
<title id="title">Does the extended model predict better?</title>
<desc id="desc">All four 95% confidence intervals for correlation gain cross zero. Two tests address trafficking and two address responses to retinal.</desc>
<rect width="965" height="366" rx="10" fill="#f4f8f7"/>
<g font-family="DejaVu Sans, sans-serif" fill="#173345">
<text x="24" y="37" font-size="22" font-weight="bold">Does the extended model predict better?</text>
<text x="24" y="65" font-size="16">Change in Spearman correlation with 95% CI by position</text>
<text x="24" y="101" font-size="15" font-weight="bold" fill="#05574e">Trafficking with additional structural data</text>
<text x="24" y="208" font-size="15" font-weight="bold" fill="#814516">Response with an added energy estimate</text>
<text x="755" y="100" font-size="14" font-weight="bold">Change [95% CI]</text>''']
    for x, label in [(-.08,'−0.08'),(-.04,'−0.04'),(0,'0'),(.04,'+0.04'),(.08,'+0.08'),(.12,'+0.12')]:
        color = '#6d7e8b' if not x else '#c5d6d7'
        for y in (110,217):
            lines.append(f'<path d="M{point(x)} {y}v72" stroke="{color}" stroke-width="1.5"/>')
        lines.append(f'<text x="{point(x)}" y="311" text-anchor="middle" font-size="14">{label}</text>')
    for d,y in zip(validation+energy,[131,167,238,274]):
        color='#097164' if 'structure' in d else '#984d1b'
        caption=(d.get('structure') or d['segment'])+' · '+d['n_substitutions']+' variants'
        est,lo,hi = d['delta_rho'],d['ic025'],d['ic975']
        interval = f'{num(est)} [{num(lo)} to {num(hi)}]'
        lines.extend([f'<text x="24" y="{y+5}" font-size="16">{caption}</text>',
                      f'<path d="M{point(lo)} {y}H{point(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>',
                      f'<circle cx="{point(est)}" cy="{y}" r="7" fill="{color}" stroke="white" stroke-width="1"/>',
                      f'<text x="755" y="{y+5}" font-size="14">{interval}</text>'])
    lines.append('''<text x="24" y="344" font-size="15">All four estimates are uncertain. Every interval includes zero gain.</text>
</g></svg>
''')
    return '\n'.join(lines)


if __name__=='__main__':
    (BASE/'intervals.svg').write_text(render())
