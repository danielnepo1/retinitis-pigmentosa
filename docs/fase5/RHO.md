# RHO · testar a transferência de resposta entre ensaios

**A medida adicional de resposta a YC-001 falhou no critério de transferência.** Quando o modelo treinado em McKee foi aplicado a posições novas de Roushar, o erro passou de 0,3998 para 0,4213 em log₂ da razão de intensidade. A incerteza abrange zero. A hipótese de ganho em sinalização sob luz continua bloqueada. [Protocolo de transferência](PROTOCOLOS/RHO.md) · [Função complementar](PROTOCOLOS/FUNCAO.md) · [Pergunta original](../fase4/PROTOCOLOS/RHO.md)

## O teste que foi possível executar

Em ambas as séries-alvo, medimos a razão de intensidade de superfície com e sem 9-cis-retinal. A exposição que entra como preditor é outra, a diferença YC-001 menos veículo do estudo de Manian. Usamos as tabelas S1 originais. O programa confere ambos os valores de Roushar com a cópia CSV, a identidade do resíduo na P08100 v250, os hashes da Fase 4, a razão McKee e a subtração em Manian. A versão curta S131P da figura funcional não passa nesse mapeamento. [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) · [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) · [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/)

Treino em HEK293T, com substituição como observação e posição como unidade para reamostrar e avaliar. Das 6.612 missense, 6.340 têm os dois basais. McKee fornece 660 trocas elegíveis de sequência, 653 completas em 47 posições, nas regiões 74–97 e 287–309. Das 119 missense de Roushar retiramos 12 por sobreposição posicional com McKee e 5 por dados incompletos. Restaram **102 em 74 posições**, sem recalibração. A variante testada precisa ter sido ensaiada por Manian. Os dois estudos de 9-cis compartilham pesquisadores e plataforma. Há independência de posição entre painéis e mudança de seleção das variantes, sem replicação clínica ou cegamento.

M0 usa a média no treino. B usa os dois escores basais de Manian e seus quadrados. A inclui ainda a diferença com YC-001. Penalização ridge 1, padronização e ajuste dentro de cada treino. O delta contém o negativo de um dos basais e pode carregar erro de mensuração. A sensibilidade retira esse basal e seu quadrado dos dois modelos, mantendo o mesmo conjunto de trocas. O resultado da Fase 4 sobre extrapolação por segmento usava outro modelo e razões em escala original. Aquela falha continua registrada. [Matriz de entradas](../../resultados/fase5/rho/pares.csv) · [Previsões individuais de trocas](../../resultados/fase5/rho/predicoes.csv)

| Avaliação | MAE M0 | MAE B | MAE A | B − A e intervalo nominal de 95% |
|---|---:|---:|---:|---|
| McKee, retenção por posição | 0,2283 | 0,2045 | 0,2009 | +0,00362 [−0,00231 a +0,00952] |
| McKee, três segmentos | 0,2998 | 0,3026 | 0,2984 | +0,00422 [−0,00126 a +0,00978] |
| McKee → Roushar | 0,5581 | 0,3998 | 0,4213 | −0,02148 [−0,04586 a +0,00202] |
| Roushar, interna, 114 trocas | 0,1989 | 0,1579 | 0,1574 | +0,00047 [−0,00421 a +0,00476] |
| McKee, 27/37 °C, secundário | 0,1519 | 0,1515 | 0,1449 | +0,00659 [+0,00020 a +0,01319] |

![Ganho por comparação e previsão de cada variante no painel externo](../../resultados/fase5/rho/transferencia.png)

As 10.000 reamostragens de posições mantêm as previsões fixas. Com 2.000 reajustes independentes por posição de treino e teste externo, o intervalo do ganho externo vai de −0,07067 a +0,00481. Retirando o basal Octant, o aparente ganho interno sobe para +0,01217 [0,00340 a 0,02117], mas o ganho externo fica em +0,00124 [−0,03024 a +0,03317]. Temperatura é um desfecho secundário plausivelmente associado a dobramento. O intervalo nominal não corrige multiplicidade nem demonstra especificidade. [Todos os contrastes](../../resultados/fase5/rho/contrastes.csv) · [MAE, RMSE e correlações](../../resultados/fase5/rho/desempenho.csv)

**Diagnósticos após o resultado.** O log₂ da razão foi negativo em 549/653 trocas de McKee e em 4/102 do teste externo. A previu valor negativo para 67/102. O ordenamento melhorou (Spearman 0,686 para 0,730) enquanto o MAE piorou. P53R, R135L e R135G tiveram os três maiores erros absolutos de A. Por segmento, o ganho foi positivo em dois grupos de 23 posições e negativo no segmento 5, composto por uma única posição. Seleção de variantes, escala e efeitos de teto são alternativas à explicação por mecanismo de correção. O teste não permite excluir ganho pequeno nem afirmar equivalência.

## O que foi medido diretamente sobre função

- **R135G** teve tráfego composto 0,721, delta YC-001 +0,033 e razão de superfície +Ret/Apo 1,686. Na figura 5B, a constante de ativação de transducina após luz foi 4,4 contra 3,5 × 10⁻³ s⁻¹ no WT, razão 1,26. A amplitude de fluorescência foi parcial. Uma constante de aproximação ao platô maior pode coexistir com sinal final menor. O painel foi selecionado por resposta de superfície. A deleção ΔN73 fica fora das missense. A figura 5A e o texto citam S131P, enquanto P08100 tem **Leu131** e S1 diz L131P. Mantivemos L131P na análise de superfície conforme S1, sem lhe atribuir o resultado de pigmento de S131P. Sobra uma única missense para comparação quantitativa de Gt. [Leitura de Gt](../../resultados/fase5/rho/transducina.csv) · [Figura 5 e métodos](https://pmc.ncbi.nlm.nih.gov/articles/PMC9399271/)
- **D190N** ilustra por que a quantidade de pigmento importa. Em modelo murino, a taxa espontânea por molécula foi estimada em cerca de 16 vezes o WT. As taxas por bastonete foram 0,007 e 0,008 s⁻¹, respectivamente, com menor conteúdo funcional. A taxa molecular foi derivada da taxa celular e da quantidade de pigmento. É uma comparação contextual posterior, sem juntar numericamente essas medidas ao T humano de 0,469. [Silverman, figura 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7502766/) · [Matriz funcional](../../resultados/fase5/rho/funcoes.csv)
- **P23H** teve melhora de tráfego e pior degeneração em um modelo de roedores. Os estudos de temperatura de fusão e regeneração de pigmento com outros ligantes têm condições próprias. Faltam leituras de estabilidade e sinalização emparelhadas nessa série de variantes. [Athanasiou](https://pubmed.ncbi.nlm.nih.gov/28065882/) · [Pashandi](https://pubmed.ncbi.nlm.nih.gov/41358132/)

## OCT-980

A FDA registrou em 26/10/2026 um corretor de rodopsina da Octant para RHO-adRP como medicamento órfão. A empresa identifica o produto como OCT-980 e anunciou Fast Track em 17/12. O registro atualizado em 17/12/2026 descreve fase 1/2, recrutamento, 18 participantes estimados e segurança e tolerabilidade como desfecho primário, sem resultados depositados. A designação é regulatória. [FDA](https://www.accessdata.fda.gov/scripts/opdlisting/oopd/detailedIndex.cfm?cfgridkey=1155126) · [Octant](https://www.octant.bio/news/octant-receives-fda-fast-track-designation-for-oct-980-in-rhodopsin-associated-autosomal-dominant-retinitis-pigmentosa) · [NCT07408232](https://clinicaltrials.gov/study/NCT07408232)

O site declara 6.612 trocas com e sem OCT-980. A visualização pública v0.2.7 contém cores de exibição em uma grade 348 × 20, sem chaves de troca e escores de ensaio. A ligação à publicação descreve o mapa basal. A tabela de resposta de Manian identifica YC-001. Não recuperamos a matriz quantitativa de OCT-980 e não reconstruímos valores por cor. [Mapa do patrocinador](https://www.octant.bio/pipeline) · [Dados necessários](PENDENCIAS_ACESSO.md)
