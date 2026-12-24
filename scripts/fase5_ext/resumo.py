"""Resumo de três páginas. Números e ressalvas remetem às tabelas auditadas da extensão."""
import os
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'resultados/fase5_ext'
DEST = ROOT/'relatorios/Fase5-continuidade.pdf'
W,H = A4
M = 39
B = W-2*M
INK = '#142F43'
TEAL = '#046D67'
RED = '#A14124'
LIGHT = '#ECF5F3'
GRAY = '#425B67'

for name, suffix in [('D',''), ('B','-Bold')]:
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/dejavu/DejaVuSans'+suffix+'.ttf'))
os.environ['SOURCE_DATE_EPOCH'] = str(int(datetime(2026,12,24,tzinfo=timezone.utc).timestamp()))
c = canvas.Canvas(str(DEST),pagesize=A4, invariant=1, pageCompression=1)
c.setCreator('scripts/fase5_ext/resumo.py')
c.setSubject('Síntese executiva de pesquisas em RHO, metabolismo, RNA e recuperação funcional')
c.setAuthor('Retinose pigmentar | Biblioteca de pesquisa')
c.setTitle('Fase 5 | O que mudou com as novas medidas funcionais')


def bar(x,y,w,h,color):
    c.setFillColor(colors.HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def line(y, string, size=10, font='D', color=INK, x=M, right=False, limit=B):
    assert pdfmetrics.stringWidth(string,font,size) <= limit+0.1, string
    c.setFont(font,size)
    c.setFillColor(colors.HexColor(color))
    (c.drawRightString if right else c.drawString)(x,H-y,string)


def para(y, string, size=10.5, color=INK, w=B, x=M, stop=779, font='D'):
    lines = simpleSplit(string,font,size,w)
    end = y + size*1.41*(len(lines)-1)
    assert end <= stop, (string[:35],end,stop)
    for i,s in enumerate(lines):
        line(y + size*1.41*i,s,size,font,color,x,limit=w)
    return end


def page(n,topic,title):
    bar(0,0,W,6,TEAL)
    line(36,'RETINOSE PIGMENTAR    /    FASE 5     +     CONTINUIDADE',8.5,'B',TEAL)
    line(36,'24 DEZ 2026     ·     %02d / 03'%n,8.5,'B',GRAY,W-M,True)
    line(67,topic,10,'B',RED)
    line(97,title,21.0,'B')
    bar(M,789,B,1,'#C7D7D6')
    line(809,'Pesquisa translacional   /   Dados públicos e resultados agregados',8.3,'D',GRAY)
    line(809,'Edição de 24.12.2026',8.3,'B',TEAL,W-M,True)


def plot(y,path,h):
    path = OUT/path
    with Image.open(path) as im:
        w0,h0 = im.size
    scale = min(B/w0,h/h0)
    c.drawImage(ImageReader(str(path)), (W-w0*scale)/2, H-y-h0*scale, w0*scale,h0*scale,mask='auto')


def panel(y,h,title,text):
    bar(M,y,B,h,LIGHT)
    bar(M,y,3,h,TEAL)
    line(y+21,title,11.8,'B',TEAL,M+14)
    para(y+40,text,10.1,w=B-28,x=M+14,stop=y+h-9)


page(1,'01    /    RODOPSINA','Quando o tráfego e a luz divergem')
para(125,'De 34 substituições de RHO, 23 atingiram o corte de tráfego de 0,70. Em 9 dessas 23, o sinal normalizado sob luz ficou abaixo do mesmo corte. Cinco discordâncias persistiram ao considerar as margens de erro reportadas.',11.3,stop=166)
plot(177,'rho/funcao.png',244)
para(437,'Tráfego medido em células humanas HEK293T e sinal de rodopsina humana em levedura. O corte descreve os ensaios. A amostra selecionada impede inferir prevalência clínica.',9.1,GRAY,stop=457)
line(487,'Uma associação no painel dirigido não garantiu previsão em outro painel',12,'B')
para(509,'Ao excluir posições inteiras do treino, o tráfego isolado reduziu o erro absoluto médio de 0,488 para 0,307. Acrescentá-lo ao modelo de química e posição reduziu o erro em 0,071, com intervalo de 95% de −0,037 a +0,174. O ganho incremental é incerto.',stop=554)
para(574,'Em 20 posições distintas de outro painel do mesmo laboratório, o modelo ampliado teve erro de 0,449 e a média simples, 0,269. Só uma das 20 trocas tinha tráfego abaixo de 0,70. Seleção, escala e hospedeiro podem limitar a transferência.',stop=621)
panel(641,96,'O teste de maior valor','Obter o Dataset S02 de Chen, com dicionário, e testar a previsão de atividade sob luz em posições reservadas. Separar atividade no escuro, abundância e resposta ao ligante. A164V teve sinal baixo em levedura e pigmento funcional em sistema mamífero.')
para(758,'Fontes    Scott, Genetics, PMID 30514708 e tese de Toronto, 1807/102948. Manian, PMID 42525778. Chen, DOI 10.1073/pnas.2624087123. Análise e intervalos em RHO.md.',8.5,GRAY)
c.showPage()

page(2,'02    /    ENERGIA, RNA E LISOSSOMOS','O tecido pode ocultar diferenças celulares')
line(123,'Metabolismo   /   A mesma retina forneceu seis medidas',12.0,'B',TEAL)
plot(136,'energia/transferencia.png',196)
para(349,'Em P4, seis amostras por grupo, a previsão de ATP proporcional ao NAD+ teve ganho de +0,132 frente à persistência, com intervalo de −0,301 a +0,450. A normalização publicada mudou a estimativa para −0,044. Em outro estudo, com 1,9-DDF, ATP e marcação de cones chegaram a 114% e 9% do controle. São médias de ensaios distintos. Arr3 não mede visão.',10,stop=399)
line(429,'Glia   /   A queda tardia de CLRN1 não se repetiu',12,'B',TEAL)
plot(441,'rna/glia.png',192)
para(649,'Nos 21 organoides USH2A e USH1C, os quatro contrastes principais de CLRN1 foram positivos. Um deles mudou de sinal na análise de influência com rótulo alternativo. Há controles comuns e poucas linhagens. Sob ASCL1, a magnitude do sinal neuronal dependeu da profundidade.',10,stop=688)
para(711,'IDUA   /   No epitélio pigmentar saudável, apenas dois de quatro doadores tiveram RNA detectável nas duas regiões. O contraste regional inverteu com o filtro de núcleos. O tecido que inicia a lesão permanece desconhecido.',10,INK,stop=746)
para(760,'Fontes    PMID 34878972 e 38739438. GEO GSE220155, GSE290344, GSE337805, GSE246169 e GSE322628. Ver ENERGIA.md, RNA.md e LISOSSOMOS.md para unidades, sensibilidades e limites.',8.5,GRAY)
c.showPage()

page(3,'03    /    FUNÇÃO VISUAL E DECISÕES','O que os dados clínicos permitem concluir')
line(132,'PIONEER   /   Sensibilidade e desempenho em tarefas',12.4,'B',TEAL)
for i,(n,k) in enumerate([('6 de 10','corte de sensibilidade'),('4 de 8','melhora em tarefas'),('0 a 4','com ambas documentadas')]):
    x=M+i*B/3
    bar(x,150,B/3-4,65,LIGHT)
    line(180,n,19,'B',RED if i==2 else INK,x+10)
    line(199,k,9,'D',GRAY,x+10,limit=B/3-16)
para(236,'O estudo foi aberto, com segurança como objetivo primário. Uma oclusão arterial ocular transitória teve intensidade grave. O limiar de 0,6 log foi definido retrospectivamente. Os dados em tarefas com óculos vêm do patrocinador. Mesmo variando o resultado dos dois ausentes, os totais permitem associações positivas ou negativas. O caso de 2021 pertence à mesma série.',10.4,stop=304)
line(326,'Transplante e glia   /   Como reconhecer recuperação',12.4,'B',TEAL)
para(347,'Nos cinco documentos de Hirami, o desfecho de sobrevida do enxerto é anatômico. A emenda final corrigiu a direção do limiar de luz. A persistência em duas pessoas por 104 semanas não demonstra integração local. Nos modelos de PROX1, estágio e duração importam. Falta separar preservação, geração de neurônios e transmissão em circuito.',10.4,stop=409)
line(438,'Prioridades de acesso e validação',13,'B')
for i,(day,s) in enumerate([
 ('30 dias','Confirmar a inclusão do S02 e seu dicionário por via autorizada. Verificar com o custodiante, após autorização de contato, a elegibilidade para RUSH2A.'),
 ('90 dias','Com o S02, aplicar o protocolo congelado. Sem ele, manter o bloqueio e buscar outra série de atividade com referência e denominadores verificáveis.'),
 ('180 dias','Confrontar, se disponíveis, energia e função de cones na mesma unidade. Exigir diferenciações independentes para RNA e resultados por visita para tarefas.')]):
    y=466+i*55
    line(y,day,10.4,'B',TEAL)
    para(y,s,10,w=B-79,x=M+79,stop=y+33)
panel(629,98,'Nenhuma compra justificada neste momento','O acesso ao texto isolado de Chen pode não incluir o XLSX. O apêndice do PIONEER só resolveria a concordância se trouxer a tabulação conjunta. Nenhum resultado estabelece cura, eficácia de uma combinação ou recuperação completa da visão.')
para(751,'Fontes    PIONEER, PMID 42842903, NCT03326336 e comunicado do patrocinador. Hirami, PMID 38065067 e DOI 10.17632/963bbxfx9s.1. Ver CLINICA.md, PARECER.md e PENDENCIAS_ACESSO.md.',8.5,GRAY)
c.showPage()
c.save()
print('Resumo · 3 páginas')
