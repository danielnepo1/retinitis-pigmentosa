"""Painéis vetoriais gerados a partir das duas tabelas de resultados."""
from html import escape
from fontes import HERE,read


def br(x):
    return f'{x:.2f}'.replace('.',',').replace('-','−')


def svg():
    bits=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="656" viewBox="0 0 1040 656" role="img" aria-labelledby="titulo legenda">',
          '<title id="titulo">Contrastes de RNA e sensibilidade das associações à rede</title>',
          '<desc id="legenda">Em cinco tempos de PDE6B, os perfis de cones e de metabolismo divergem. Ao exigir maior confiança nas conexões, a correlação com amplitude inicial desaparece para o painel metabólico.</desc>',
          '<rect width="1040" height="656" fill="#f6f9f8"/>',
          '<g font-family="DejaVu Sans, sans-serif">']
    navy='#123849'
    gray='#3b5361'
    green='#057767'
    rust='#973f20'
    def label(x,y,text,size=15,color=navy,bold=0,anchor='start'):
        bits.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(text)}</text>')
    def line(x,y,u,v,color='#c8d9d5',width=1):
        bits.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}"/>')
    def mark(x,y,color,solid):
        if solid:bits.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}"/>')
        else:bits.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{color}"/>')
    label(30,36,'RETINOSE PIGMENTAR     /     ANÁLISE EXPLORATÓRIA',15,green,1)
    label(30,82,'Um sinal que depende do contexto',30,navy,1)
    line(30,105,1010,105)
    label(30,142,'Organoides com alteração em PDE6B',21,navy,1)
    label(552,142,'Rede física e amplitude inicial',21,navy,1)
    label(30,170,'Diferença relativa de RNA frente ao controle',16,gray)
    label(552,170,'Correlação com menor amplitude no ERG',16,gray)
    mark(43,205,green,True)
    label(57,210,'Metabolismo',15,green,1)
    mark(237,205,rust,False)
    label(251,210,'Cones',15,rust,1)
    mark(566,205,green,True)
    label(580,210,'Corte 400',15,green,1)
    mark(758,205,rust,False)
    label(772,210,'Corte 700',15,rust,1)
    points=read(HERE/'temporal.csv')
    y=lambda v:356-108*v
    for t in [-1,-.5,0,.5,1]:
        line(92,y(t),489,y(t),gray if t==0 else '#c8d9d5')
        label(79,y(t)+5,br(t),14,gray,0,'end')
    for module,color,solid in [('metabolismo',green,True),('cones',rust,False)]:
        prof=[float(row['mediana']) for row in points if row['modelo']=='PDE6B' and row['modulo']==module and row['contraste'].startswith('D')]
        assert len(prof)==5
        xx=[98+(day-90)*2.75 for day in (90,123,151,180,230)]
        for i in range(1,5):line(xx[i-1],y(prof[i-1]),xx[i],y(prof[i]),color,2.5)
        for i,v in enumerate(prof):mark(xx[i],y(v),color,solid)
    for x,t in zip(xx,('90','123','151','180','230')):label(x,492,t,14,gray,0,'middle')
    label(275,520,'Dia de diferenciação do modelo',15,gray,0,'middle')
    rows=[r for r in read(HERE/'robustez.csv') if r['n']=='9']
    X=lambda v:765+215*v
    for t in (-.5,0,.5,1):
        line(X(t),229,X(t),468,gray if t==0 else '#c8d9d5')
        label(X(t),492,br(t),14,gray,0,'middle')
    for i,key in enumerate(('H01','H03','H06','M04')):
        cy=257+62*i
        label(562,cy+6,key,17,navy,1)
        links=[X(float(r['rho'])) for r in rows if r['modulo']==key]
        line(links[0],cy,links[1],cy,'#a5bbb6',3)
        mark(links[0],cy,green,True)
        mark(links[1],cy,rust,False)
    label(820,520,'Spearman em nove genes comuns',15,gray,0,'middle')
    line(30,544,1010,544)
    label(30,573,'Log₂ da razão em CPM após somar 1. Os pontos',15,gray)
    label(30,596,'representam culturas distintas. A expressão de RNA',15,gray)
    label(30,619,'não mede fluxo metabólico ou sobrevivência.',15,gray)
    label(552,573,'No módulo M04, ρ passou de 0,70 para 0,004.',15,gray)
    label(552,596,'Os cortes referem-se ao grau de confiança das',15,gray)
    label(552,619,'conexões no STRING. Não há validação clínica.',15,gray)
    bits.append('</g></svg>')
    return '\n'.join(bits)+'\n'


if __name__=='__main__':(HERE/'painel.svg').write_text(svg(),encoding='utf-8')
