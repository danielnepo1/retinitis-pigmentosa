# RHO · A previsão de superfície se transfere para outras posições?

**F2 · Reanálise retrospectiva.** O ganho por adicionar a resposta a YC-001 permanece sem demonstração. A calibração física de superfície exige controles de referência repetidos por lote. As leituras de levedura de Scott medem outro sinal. O [teste primário de atividade sob luz](../fase4/PROTOCOLOS/RHO.md) continua aguardando S02 final de Chen. Nenhuma das medidas estabelece função visual.

## Reproduzir

Na raiz do projeto, com NumPy 2.3.5 e Python 3.12, use

~~~sh
python -m retina_matrix.rho
python -m unittest discover -s tests/matrix -p test_rho.py -v
~~~

O primeiro comando executa os ajustes e imprime um relatório JSON. O [relatório versionado](../../manifests/matrix/rho.json) guarda os resultados agregados. O [teste](../../tests/matrix/test_rho.py) verifica o relatório, os grupos de retenção, perturbações dos alvos e a integridade das entradas.

Os dados são os [pares](../../resultados/fase5/rho/pares.csv) da Fase 5 com nove casas decimais. A [matriz](../../resultados/fase4/rho/matriz.csv) fornece apenas a identidade da troca, posição e segmento. Os [arquivos de origem e direitos](../../manifests/fase5/rho_idua_fontes.csv) documentam [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/), [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) e [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/). O programa exige os hashes da edição avaliada, interrompe em ausências indevidas, sobreposição ou mudança de versão e não carrega dados por rede.

## Reprodução do protocolo congelado

No ensaio de superfície em células HEK293T, o alvo é log₂ da intensidade com 9-cis-retinal dividida pela intensidade de referência Apo. O [protocolo](../fase5/PROTOCOLOS/RHO.md) define M0 como média no treino. B usa dois basais de Manian, MEE e veículo, e seus quadrados. A acrescenta a diferença YC-001 menos veículo. Uma troca sem os preditores medidos exigidos fica fora do domínio. A penalização ridge é 1, com intercepto livre e padronização por treino. O ajuste dá peso igual às trocas.

- Em McKee, 653 das 660 trocas têm entradas completas em 47 posições. Omitimos a cada vez todas as trocas de uma posição e, na sensibilidade, de um segmento. Há três segmentos representados.
- Em Roushar, das 119 trocas, excluímos da transferência 12 em posições de McKee, incluindo qualquer posição de McKee com covariáveis ausentes. Outras cinco têm entradas incompletas. Restam 102 em 74 posições disjuntas.
- Os diagnósticos incluem o ajuste apenas com MEE e MEE² como basais, o recorte por posição em Roushar completo e a razão de temperatura de McKee, com seus respectivos alvos. Roushar interno tem função descritiva e não determina o modelo de transferência.

Os resultados usam erros absolutos das trocas agregados por posição antes de calcular a média (MAE). O viés é a média do resíduo observado menos previsto, com os mesmos pesos. A raiz do erro quadrático médio usa a mesma ponderação no quadrado do resíduo. A correlação de Spearman usa as trocas e fica ausente se uma variável é constante. Os pontos do gráfico agregam cada eixo por posição. A distância entre médias pode ocultar erros individuais, portanto o MAE não é calculado a partir do gráfico.

| Recorte com dois basais | MAE de M0 | MAE de B | MAE de A | Ganho B − A e IC nominal de 95% |
|---|---:|---:|---:|---|
| McKee por posição | 0,22833 | 0,20453 | 0,20091 | +0,00362 [−0,00231 a +0,00952] |
| McKee por segmento | 0,29982 | 0,30264 | 0,29843 | +0,00422 [−0,00126 a +0,00978] |
| Transferência para Roushar | 0,55806 | 0,39983 | 0,42132 | −0,02148 [−0,04586 a +0,00202] |

Os intervalos usam 10.000 reamostragens pareadas de posições com previsões fixas e semente 4701. O ganho na transferência teve intervalo de −0,07067 a +0,00481 ao reamostrar separadamente posições de treino e teste e refazer cada ajuste 2.000 vezes, semente 5105. Ambos usam PCG64. O protocolo exige limite inferior positivo no teste por posição e na transferência, direção positiva por segmento e desempenho de A melhor que M0 nos três. Os intervalos principais cruzam zero.

Depois dos cálculos, o programa coteja as 4.350 linhas de [previsões históricas](../../resultados/fase5/rho/predicoes.csv), três previsões por linha, os [30 registros de modelos](../../resultados/fase5/rho/desempenho.csv) e os [dez contrastes](../../resultados/fase5/rho/contrastes.csv). A divergência máxima arredondada foi de 10⁻⁹, dentro da tolerância de 10⁻⁷ para arredondamento dos derivados.

## Diagnósticos novos e exploratórios

**Mudança de distribuição.** Em McKee, 549 de 653 razões em log₂ são negativas, frente a 4 de 102 na transferência. Apenas duas das 102 trocas têm algum preditor fora dos extremos individuais de treino, ambas em MEE. A verificação marginal não detecta toda extrapolação conjunta nem diferenças sistemáticas na resposta. O viés de B é +0,39964 e o de A +0,41665. A correlação de 0,730 para A coexiste com essa subestimação.

| Faixa de MEE segundo quartis do treino | Trocas de teste | Posições | MAE de B | MAE de A |
|---|---:|---:|---:|---:|
| Q1 | 59 | 43 | 0,37135 | 0,40731 |
| Q2 | 15 | 13 | 0,46949 | 0,48343 |
| Q3 | 17 | 15 | 0,45708 | 0,45849 |
| Q4 | 11 | 10 | 0,41258 | 0,40786 |

As faixas têm limites superiores fechados. Uma posição pode ter trocas em várias faixas. Os indicadores são diagnósticos, sem seleção posterior de subgrupos para reivindicar ganho.

**Intervalos preditivos exploratórios.** Este segundo ajuste divide as 47 posições de McKee em 28 para treinar (383 trocas) e 19 para calibrar (270 trocas), por permutação das posições ordenadas, PCG64 3103. Cada posição de calibração fornece o máximo erro absoluto dentre suas trocas. Para cobertura simultânea nominal de 90% de uma nova posição, usamos como raio o 18º menor dos 19 máximos, arredondando para cima 0,90 × (19 + 1). O modelo treinado nas 28 posições permanece fixo. Os centros dos intervalos diferem das previsões do protocolo histórico, ajustadas nas 47 posições.

| Modelo | Posições com todas as trocas cobertas | Cobertura | Largura total em log₂ |
|---|---:|---:|---:|
| M0 | 59/74 | 79,7% | 1,602 |
| B | 71/74 | 95,9% | 1,629 |
| A | 72/74 | 97,3% | 1,603 |

Os intervalos são amplos. McKee tem muito mais trocas por posição que Roushar. A mudança de seleção, número de trocas, escala e distribuição do alvo compromete a hipótese de intercambiabilidade entre posições de calibração e teste. Não há garantia de cobertura futura. Os intervalos de Wilson no relatório para as proporções são apenas descritivos sob independência das posições.

**Isolamento da informação.** A função de transferência aceita somente medições de treino, posições de ambos os painéis, preditores e chaves das trocas de teste. Grava no relatório o SHA-256 de uma representação JSON canônica (números arredondados a nove casas) dos dados permitidos, protocolo, parâmetros, partição de calibração, intervalos e previsões. A perturbação de todos os alvos de teste em memória altera os erros e a cobertura, preservando o selo. Como as fontes já são conhecidas e compartilham plataforma e pesquisadores, essa verificação de software não equivale a avaliação cega. Uma revisão independente exige novas observações em armazenamento separado e parâmetros congelados antes da avaliação.
