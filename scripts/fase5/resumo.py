"""Resumo editorial em três páginas, com as mesmas figuras das análises."""
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
W, H = A4
PAD = 43
AREA = W - 2 * PAD
NAVY, GREEN, GREY, AMBER = '#112E42', '#096459', '#425C68', '#904317'
FONTS = Path('/usr/share/fonts/truetype/dejavu')
for code, file in [('D', 'DejaVuSans'), ('B', 'DejaVuSans-Bold')]:
    pdfmetrics.registerFont(TTFont(code, str(FONTS / (file + '.ttf'))))


def write(x, y, s, size=10, color=NAVY, font='D'):
    if x + pdfmetrics.stringWidth(s, font, size) > W - PAD + .01:
        raise ValueError(s)
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size)
    pdf.drawString(x, H - y, s)


def paragraph(y, s, size=10.4, lead=15, color=NAVY, pad=0):
    for line in simpleSplit(s, 'D', size, AREA - 2 * pad):
        write(PAD + pad, y, line, size, color)
        y += lead
    return y


def page(i, category, title, intro):
    pdf.setFillColor(HexColor(GREEN))
    pdf.rect(PAD, H - 32, 38, 4, fill=1, stroke=0)
    write(PAD, 53, 'RETINOSE PIGMENTAR    /    FASE 5     •     ' + category, 9.4, GREEN, 'B')
    write(PAD, 92, title, 22, NAVY, 'B')
    y = paragraph(118, intro, 11.2, 16, GREY)
    pdf.setStrokeColor(HexColor('#C2D7D8'))
    pdf.line(PAD, 48, W - PAD, 48)
    write(PAD, H - 29, 'Pesquisa computacional    /    24 dez 2026    /    Relatório e fontes no GitHub', 8.5, GREY)
    pdf.linkURL('https://github.com/danielnepo1/retinose-pigmentar/blob/fase5/validacao-funcional/docs/fase5/RELATORIO_FINAL.md',
                (PAD, 22, 416, 42), relative=0, thickness=0)
    write(W - 84, H - 29, '0%d / 03' % i, 9, GREEN, 'B')
    return y + 8


def chart(y, path, note):
    im = ImageReader(str(ROOT / 'resultados/fase5' / path))
    w, h = im.getSize()
    height = AREA * h / w
    pdf.drawImage(im, PAD, H - y - height, AREA, height)
    return paragraph(y + height + 11, note, 8.2, 11.4, GREY) + 13


def block(y, title, msg):
    write(PAD, y, title, 12.3, GREEN, 'B')
    return paragraph(y + 19, msg) + 13


def end(y, msg):
    y = max(y, 712)
    pdf.setFillColor(HexColor('#EAF4F1'))
    pdf.roundRect(PAD, H - y - 68, AREA, 68, 6, fill=1, stroke=0)
    write(PAD + 12, y + 17, 'DECISÃO DE PESQUISA', 8.6, AMBER, 'B')
    if paragraph(y + 33, msg, 9.1, 12.4, NAVY, 12) > y + 71 or y + 68 > H - 56:
        raise ValueError('O conteúdo ultrapassou o espaço da página')
    pdf.showPage()


if __name__ == '__main__':
    pdf = Canvas(str(ROOT / 'relatorios/Fase5-resumo.pdf'), pagesize=A4, invariant=1)
    pdf.setTitle('Retinose pigmentar • Decisões de pesquisa da Fase 5')
    pdf.setAuthor('Projeto Retinose Pigmentar')
    y = page(1, 'RODOPSINA', 'O ganho de previsão não se confirmou',
             'A resposta molecular a YC-001 acrescenta informação à expressão basal para prever a resposta de superfície a outro composto? No painel externo, o erro médio absoluto aumentou de 0,3998 para 0,4213.')
    y = chart(y, 'rho/transferencia.png',
              'Manian, McKee e Roushar. O desfecho é o log₂ da razão de intensidade de superfície com e sem 9-cis-retinal. Posições têm peso igual. As variantes já tinham medições basais.')
    y = block(y, 'O que foi retido no teste',
              'O treino incluiu 653 trocas em 47 posições. O teste incluiu 102 trocas em 74 posições diferentes. O ganho estimado foi −0,0215, com intervalo nominal de 95% de −0,0459 a +0,0020. Ao reajustar o modelo em cada reamostragem, o intervalo também incluiu zero.')
    y = block(y, 'Uma diferença entre os painéis limita a transferência',
              'A intensidade diminuiu em 549 das 653 trocas no treino e em 4 das 102 no teste. O modelo ampliado previu queda em 67. Seleção, escala e efeito de teto podem explicar parte do erro. As equipes dos estudos têm pesquisadores em comum.')
    y = block(y, 'A função ainda é a pergunta central',
              'Apenas R135G pôde ser vinculada quantitativamente ao ensaio selecionado de ativação de transducina. A constante cinética maior coexistiu com amplitude parcial. Falta a matriz própria de OCT-980. Não há conclusão clínica sobre o produto.')
    end(y, 'Priorizar a tabela S2 final de Chen, com dicionário, luz, escuro e abundância. Usar o protocolo anterior e manter posições inteiras fora do treino. As minutas não foram enviadas.')

    y = page(2, 'RNA E ESTADO CELULAR', 'O sinal de CLRN1 muda entre estágios',
             'Em organoides RPGR, o contraste de CLRN1 na glia de Müller passou de +1,396 no dia 150 para −3,045 no dia 200, em log₂. Os dois métodos de anotação concordam na direção nesses dias, mas selecionam células diferentes.')
    y = chart(y, 'glia/rpgr.png',
              'Li et al., Figshare v5. Oito bibliotecas, 65.101 células após filtros e duas linhagens não isogênicas. O contraste global de STAT3 inclui mudanças na composição das bibliotecas.')
    y = block(y, 'A identidade da célula é parte da incerteza',
              'No dia 150, apenas 6 das 387 células afetadas classificadas como Müller por algum método receberam ambos os rótulos. Genótipo e linhagem coincidem. Os resultados de RPGR, PRPF31 e RDH12 enfraquecem uma assinatura uniforme de CLRN1 e STAT3.')
    y = block(y, 'IDUA e a etapa ausente no ensaio de proteína',
              'Arg100Gly manteve atividade específica em uma construção codificante. No sangue de uma fonte, cerca de 1,3% das leituras do alelo tinham processamento canônico. Dois atlas saudáveis não mostraram preferência consistente do RNA de IDUA em bastonetes.')
    y = block(y, 'PROX1 e a diferença entre ciclo e destino neuronal',
              'Em camundongos de Lee, os contrastes de ciclo divergiram entre os dois desenhos. Em rd10, a diferença média de acuidade caiu de +0,1223 em P35 para +0,0017 em P60. A correspondência entre medidas e animais permanece incompleta.')
    end(y, 'Procurar replicação por linhagem e estágio. Para IDUA, comparar processamento alélico e função lisossomal em contexto ocular. Para a glia, distinguir destino neuronal, preservação de células existentes e manutenção do suporte.')

    y = page(3, 'ENERGIA E RECUPERAÇÃO', 'O tipo celular muda a previsão',
             'Em bastonetes P23H de camundongo, o lactato reduziu em cerca de 32,5% a inclinação do sinal do sensor de ATP em aglicemia. O erro de usar bastonetes de referência foi 17,2 pontos percentuais, frente a 41,9 ao misturar duas classes.')
    y = chart(y, 'metabolismo/testes.png',
              'Wögenstein e Feng. Uma condição retida por domínio. A variação de leitura do gráfico e a dispersão entre simulações não medem a incerteza entre animais.')
    y = block(y, 'A energia dos cones continua em aberto',
              'Em retina total de ratos RCS, as razões de NAD+ e ATP foram 2,225 e 1,488. A previsão proporcional errou mais que a persistência. Em cones rd1, o sentido da resposta do sensor ATP/ADP variou com o meio. Faltam medidas conjuntas de energia e função.')
    y = block(y, 'Recuperar uma tarefa exige evidência funcional',
              'Em duas pessoas com enxerto, a persistência em OCT não veio acompanhada de ganho local inequívoco. No PIONEER aberto, 6 de 10 atingiram um limiar retrospectivo com dispositivo. O objetivo primário era segurança. Houve um evento ocular de intensidade grave e transitório.')
    y = block(y, 'O que outro pesquisador pode conferir',
              'Os 33 testes anteriores e 24 novos passaram. Uma implementação separada refez as previsões de RHO e os contrastes de IDUA. RUSH2A segue sem acesso autorizado. A utilidade prognóstica em 48 meses permanece sem teste.')
    end(y, 'Nenhuma compra indicada. Buscar acesso legítimo aos suplementos e à coorte. A próxima comparação metabólica exige cones do mesmo sistema, com substrato, estado redox, ATP e função vinculados à unidade experimental.')
    pdf.save()
