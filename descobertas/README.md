# Fase 3 · O que vale investigar agora?

**A pergunta mais específica que surgiu é se a combinação do local da alteração com o efeito particular da troca ajuda a separar mecanismos de perda de função em RHO.** O experimento publicado permite medir transporte celular. Para confirmar a hipótese faltam medidas independentes de estabilidade, sinalização e função ao longo do tempo. O resultado orienta uma comparação futura. Não há demonstração de cura nem comprovação de ineditismo.

[Relatório ilustrado](../relatorios/Fase3.pdf) · [Dez simulações e cinco pares](../simulacoes/README.md) · [Atlas](../atlas-mutacional/README.md) · [Estatística](../padroes-matematicos/README.md) · [Reprodução](../validacao/fase3.md)

## Duas pistas para interpretar as variantes

### 1. O que pertence à posição e o que pertence à troca?

Cruzamos os 59 pares de RHO com [6.612 substituições testadas em células](https://pubmed.ncbi.nlm.nih.gov/42525778/). Para cada posição, retiramos todas as substituições que aparecem em qualquer lado dos pares e calculamos a média de tráfego das demais substituições na mesma posição. Essa média é o **fundo**. O **desvio** é a diferença entre o escore da troca observada e o fundo local. Um escore menor indica pior tráfego. A comparação é exploratória e ocorreu após a análise principal.

| Média com peso igual por posição | RP, 40 posições | Referência, 55 posições |
|---|---:|---:|
| Escore das trocas selecionadas | 0,476 | 0,996 |
| Fundo das demais trocas | 0,657 | 0,944 |
| Desvio em relação ao fundo | −0,181 | +0,052 |

A diferença total de cerca de **−0,520** se divide em −0,287 de fundo e −0,233 de desvio. As posições atingidas pelas variantes de RP tendem a ser sensíveis a muitas mudanças. Além disso, as trocas observadas tiveram tráfego ainda menor que a média das demais naquela posição. Essa direção persiste excluindo as três posições comuns aos grupos ou a janela de 45% a 55% de RHO. A divisão é aritmética, sem atribuição causal. A seleção das variantes, a composição dos aminoácidos e o conhecimento prévio de seus efeitos podem explicar parte do sinal.

**Um limite de H04.** De 59 alelos de RP, 19 tiveram escore ≥ 0,70. Investigar apenas tráfego baixo deixaria de fora quase um terço desse conjunto. O corte é descritivo. Esse grupo difere dos 115 registros históricos usados na [simulação de H04](../simulacoes/README.md). Repetições por posição e duas variantes que produzem K296N impedem tratar os alelos como ensaios independentes.

[Valores por alelo](rho_pares.csv) · [Quatro formas de contar](rho_resumo.csv) · [Estrutura e previsão fora da amostra](../padroes-matematicos/proteinas/README.md)

### 2. Uma orientação comum na membrana?

Em PRPH2 observamos 11 variantes de RP e uma referência na janela de 40% a 60% da proteína. Em RHO foram 21 e cinco na janela de 45% a 55%. Isso motivou um segundo cruzamento, posterior à escolha das janelas. Entre proteínas com sequência idêntica à do UniProt e anotação de domínio topológico externo ou luminal, quantas trocas caem nesses trechos, considerando **toda** a proteína?

| Grupo | Pares | RP | Referência | Diferença |
|---|---:|---:|---:|---:|
| PRPH2 | 22 | 21 | 7 | +14 |
| RHO | 59 | 26 | 15 | +11 |
| Outros oito genes combinados | 230 | 181 | 180 | +1 |

O agrupamento não se generalizou. As orientações são relacionadas, mas têm funções distintas. CRB1 e USH2A têm regiões externas tão extensas que a comparação quase não distingue variantes. Os genes têm pesos diferentes. A contagem inclui as mesmas variantes usadas para levantar a ideia. Não há teste confirmatório. [Resultados por gene](topologia.csv) · [Limites dos segmentos](segmentos.csv)

## Como os cruzamentos mudam a prioridade das dez hipóteses

| Pergunta | Consequência para a pesquisa |
|---|---|
| H01 · energia | Prioridade para proteção ampla com cones viáveis. O limiar inferido em organoides de PDE6B errou mais que uma média em outros genótipos. Medir função e metabolismo nas mesmas unidades é decisivo. |
| H02 · glia | A composição celular pode imitar a associação CLRN1–STAT3 em algumas referências. Exigir resolução por tipo celular e estágio antes de interpretar a direção. |
| H03 · NAD | O aparente benefício conjunto com H01 depende de como as equações compartilham o estresse metabólico. A relação entre essas vias continua em aberto. |
| H04 · RHO | Separar tráfego, estabilidade e sinalização. A previsão estrutural não teve ganho seguro em outro estudo. |
| H05 · RNA de USH2A | Primeira questão molecular no subgrupo elegível do éxon 13. A história natural de USH2A ajuda a definir medidas de preservação. Nem o número de registros do gene nem a simulação medem elegibilidade individual ou correção permanente. |
| H06 · ferro e epitélio | O sinal depende do estado inicial assumido. Verificar a direção da resposta em contextos distintos antes de agrupar resultados. |
| H07 · canais | O padrão em PDE6B não resistiu à correção para comparações múltiplas. A dependência funcional do canal continua mais informativa que a posição isolada. |
| H08 · glia e regeneração | A simulação depende de novas conexões e do custo de perder suporte glial. O surgimento de marcadores celulares não resolve essas duas incertezas. |
| H09 · enxerto | Primeira pergunta de reposição de células. Separar sobrevida, integração e contribuição espacial à visão. |
| H10 · função assistida | Prioridade para função assistida em perda avançada. Avaliar ganho em tarefa visual controlando treinamento e dispositivo. A resposta à luz por si só não estabelece regeneração. |

O [modelo de prioridades](../simulacoes/METODO.md) usa notas explícitas, evidência e sensibilidade a suposições. Não usamos o número de variantes como peso de eficácia. Um gene muito estudado tende a acumular mais registros.

## O que já era conhecido?

O agrupamento funcional de RHO já foi descrito [em 1993](https://pubmed.ncbi.nlm.nih.gov/8253795/). O mapa de [Manian e colaboradores](https://pubmed.ncbi.nlm.nih.gov/42525778/) descreve regiões sensíveis. A alça D2 de PRPH2 já era conhecida pela [concentração de variantes](https://pubmed.ncbi.nlm.nih.gov/39930215/) e por [mecanismos distintos em cones e bastonetes](https://pubmed.ncbi.nlm.nih.gov/37466729/). O trabalho adicional aqui é reunir os recortes, medir a decomposição e mostrar quando a extrapolação falha.

A [busca orientada no PubMed](anterioridade.tsv) registrou consultas, totais e até cinco resultados por relevância. Não cobre patentes, todos os preprints, todos os idiomas, textos integrais ou sinônimos. Buscas vazias podem decorrer dos termos escolhidos e da indexação.

**Próximo teste que poderia mudar a decisão.** Em outro conjunto de ensaios de RHO, separar posições inteiras antes de estimar parâmetros. Comparar a previsão de estabilidade e sinalização por química e topologia com a previsão que acrescenta fundo e desvio de tráfego medidos. Exigir menor erro em posições novas e intervalo de 95% da melhora acima de zero por reamostragem de posições. Se a previsão falhar ou depender da janela inicial, retirar a hipótese de prioridade. Mesmo um resultado positivo ainda precisaria de confirmação clínica.
