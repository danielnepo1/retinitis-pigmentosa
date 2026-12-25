# O que não passou nos testes

[Registro da Fase 4](../fase4/RESULTADOS_NEGATIVOS.md) · [Inventário comparado](ESTADO_FINAL.csv) · [Revisão](REVISAO.md)

**Falha de uma regra, incerteza de um efeito e indisponibilidade de dados têm consequências diferentes.** Um intervalo contendo zero deixa o ganho indeterminado. Uma regra explicitamente pior em uma condição fica contrariada naquele recorte. Um dado ausente não informa o sinal do efeito.

| Previsão examinada | Resultado desfavorável ou inconclusivo | Consequência |
|---|---|---|
| Periodicidade geral e melhor previsão ao separar componentes de tráfego | A análise histórica não sustentou periodicidade. Em 119 trocas o MAE original de 0,1081 passou a 0,1096. A extrapolação de resposta entre segmentos McKee teve MAE 1,465 contra 0,197. | [Fase 4](../fase4/RHO.md) mantida. O teste novo usa outro desfecho transformado e outras covariáveis. |
| YC-001 acrescenta valor para a resposta de superfície a 9-cis-retinal | Ganho interno de +0,00362 e externo de −0,02148. Ambos os intervalos nominais contêm zero. Correlação externa melhor com erro absoluto maior. | [RHO](RHO.md) sem ganho transferível demonstrado. Não se descartam efeitos pequenos. |
| Lactato substitui completamente glicose ou a média de duas classes WT prevê P23H | Erros absolutos de 67,5 e 41,9 pontos percentuais. Prever resposta zero errou 32,5. | [Wögenstein](METABOLISMO.md) contraria essas duas regras nessa condição. A referência da mesma classe errou menos. |
| A razão de NAD+ basta para prever a razão de ATP | Em RCS, erro 0,738. Persistência errou 0,488. M2 errou 0,188, acima de 0,172 da referência RDY. | Não escolher M2 com base em um grupo e sem validação conjunta em cones. |
| IDUA é consistentemente mais expresso nos dois tipos de fotorreceptores | Medianas relativas em bastonetes de −0,117 e zero. Há detecção rara e sensibilidade à seleção. | [IDUA](IDUA.md) sem sustentação para essa explicação simples. Vulnerabilidade celular continua em aberto. |
| Ciclo e reprogramação aumentam em paralelo | Em SMART, só 4/5.187 colunas expressaram dois marcadores de ciclo. Em 10x, sinais opostos entre ciclo e progenitor. | [PROX1](GLIA_RNA.md) sem assinatura uniforme de transição. RNA, incorporação de EdU e aquisição de função têm janelas e significados distintos. |
| CLRN1 e STAT3 respondem uniformemente | Em RPGR, CLRN1 inverteu o sinal entre D150 e D200. O efeito global de STAT3 em D200 tem direção oposta ao componente intraclasse. | A hipótese descritiva de uniformidade volta a falhar. Não há replicação entre doadores suficientes para atribuição à doença. |
| Sobrevida de enxerto e sensibilidade luminosa demonstram recuperação visual sustentada | Em dois receptores não houve ganho local inequívoco. No PIONEER o corte foi retrospectivo, com dispositivo e sem grupo randomizado. | [Recuperação](CLINICA.md) com evidência humana inicial. A eficácia comparativa para mobilidade e autonomia permanece incerta. |

Não há resultados da análise primária de Light/Dark de Chen, da matriz de OCT-980 ou do prognóstico individual RUSH2A. Também faltam dados para avaliar H01 em um único conjunto de cones e para testar as cinco combinações históricas biologicamente. [Entradas mínimas e condições de acesso](PENDENCIAS_ACESSO.md).
