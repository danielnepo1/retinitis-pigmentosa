# RHO · qual é o ganho de separar posição e substituição?

**A separação não melhorou a previsão da expressão de superfície no outro ensaio.** No estudo de Roushar, o erro absoluto médio em posições retidas foi 0,1081 com o escore composto de Manian e 0,1096 após separar fundo e desvio. Com novo ajuste a cada reamostragem, a diferença foi compatível com zero. O ensaio de sinalização sob luz continua **bloqueado por falta de escores verificáveis**.

[Protocolo original](PROTOCOLOS/RHO.md) · [Extensão exploratória](PROTOCOLOS/RHO_EXPLORATORIO.md) · [Matriz](../../resultados/fase4/rho/matriz.csv) · [Fontes](../../manifests/fase4/rho_fontes.csv) · [Parecer independente](REVISAO.md)

## O que foi medido

Todos os dados analíticos de variantes são de RHO humana. A unidade observada é a substituição de aminoácido e a unidade de agrupamento é a posição. Não há pacientes nem uma réplica biológica por variante garantida. As sequências foram verificadas contra P08100 v250, sequência 1, correspondente no atlas ao MANE NM_000539.3. As chaves são indexadas a partir de 1. A coluna HGVSP de Manian confere com a notação curta em todas as trocas.

| Fonte e sistema | Fluxo de inclusão | Uso e independência |
|---|---|---|
| Manian et al., PMID 42525778, HEK293T, imunoensaio de superfície e proximidade da membrana | 7.244 registros menos 348 paradas e 284 sinônimas. Restaram 6.612 missense em 348 posições. Ambas as medidas presentes em 6.340 | T é o composto basal publicado, maior indica mais tráfego. Os autores já o compararam com Roushar. O preprint PMID 40093169 pertence à mesma pesquisa |
| Roushar et al., PMID 35850308, HEK293T, marcação HA | 123 menos três deleções e T160T. 119 trocas, 86 posições. Conferência da cópia CSV contra a tabela S1 | log10 da intensidade de superfície Apo. Experimento distinto com seleção de variantes de retinopatia. A validação cruzada treina e testa em subconjuntos de Roushar, com Manian como entrada externa |
| McKee et al., PMID 34756884, HEK293T | 700 linhas menos 40 sem substituição. 660 trocas, 47 posições em 74–97 e 287–309 | Razão de intensidade com e sem 9-cis-retinal, não função visual. Compartilha autores e plataforma com Roushar. Nenhuma combinação de coortes |
| Estresse do retículo, mesma publicação de Manian | 39 linhas, uma duplicação, 38 trocas e 33 posições | log2 normalizado, maior indica mais estresse. Alvo exploratório do mesmo estudo |

A coluna de contatos usa 5W0P, cadeia A, geometria modificada, com posições não correspondentes removidas. Não houve fonte completa de conservação harmonizada. Não se usaram rótulos clínicos como desfechos. Consulte a [auditoria](AUDITORIA_BASE.md) para a decomposição das 59 observações de RP e a distinção dos 115 registros históricos.

## O teste que poderia contrariar a decomposição

Para cada posição, excluímos de Manian **todas as trocas que constam em Roushar**. A média restante é F. Para a troca medida, D = T − F. A identidade T = F + D torna possível comparar pesos separados com o uso direto da soma. Essa parametrização também muda a penalização ridge. F é específico deste contraste. Os campos de fundo e desvio da matriz não devem ser reutilizados como preditores do próprio T, nem confundidos com o fundo de descobertas/rho_pares.csv, cuja lista de exclusão é diferente.

O ajuste minimiza erro quadrático por troca com penalização 1 e intercepto livre. A avaliação dá o mesmo peso a cada posição ao calcular MAE e RMSE. Para cada dobra as médias, escalas e coeficientes vêm exclusivamente do treino. A posição inteira ou o segmento inteiro permanece fora do ajuste. O MAE está em log10 de intensidade e o ρ de Spearman usa todas as trocas. O valor negativo de ρ para a média de treino pode surgir mecanicamente ao excluir o grupo testado e não tem interpretação molecular.

| Modelo em Roushar | MAE | RMSE | ρ |
|---|---:|---:|---:|
| M0 média do treino | 0,4642 | 0,4832 | −0,869 |
| M1 resíduo original, região e posição fracionária | 0,3642 | 0,4423 | 0,405 |
| M2 identidades e química da troca | 0,4792 | 0,5776 | 0,024 |
| B união de M1 e M2 | 0,4373 | 0,5407 | 0,311 |
| B + F | 0,3204 | 0,4067 | 0,603 |
| B + D | 0,3180 | 0,4055 | 0,522 |
| M3 = B + T | **0,1081** | 0,1405 | 0,839 |
| S = B + F + D | 0,1096 | 0,1423 | 0,838 |

![Erros fora de posição e sensibilidades](../../resultados/fase4/rho/desempenho.png)

Adicionar T a B reduziu o MAE em 0,3293, intervalo nominal de 95% [0,2702, 0,3893]. O preditor T exige um ensaio da própria variante. Para cada comparação com S, calculamos MAE do comparador menos MAE de S. Intervalos simultâneos por Bonferroni na família de três contrastes, 10.000 reamostragens pareadas das 86 posições com previsões fixas.

| Comparador contra S | Ganho | Intervalo ajustado | Conclusão limitada ao ensaio |
|---|---:|---:|---|
| B + F | +0,21083 | [0,15125, 0,27052] | O desvio acrescenta informação ao fundo |
| B + D | +0,20833 | [0,15537, 0,26567] | O fundo acrescenta informação ao desvio |
| B + T | −0,00154 | [−0,00239, −0,00075] | Separar os coeficientes não trouxe ganho sobre a soma |

As duas primeiras direções persistiram em todas as sensibilidades. O ganho de S sobre M3 continuou negativo por segmento (−0,00083), sem a janela original (−0,00454, 66 posições), com as duas medidas de tráfego (−0,00111, 84) e sem qualquer posição dos pares históricos (−0,01361, 41). Por segmento e com duas medidas, os intervalos ajustados incluem zero. No conjunto estrutural de 108 trocas e 81 posições, acrescentar contatos a M3 deu +0,00119 [−0,00472, 0,00697]. Não se confirmou ganho estrutural.

**Verificação pós-resultado.** Como o contraste era pequeno e condicional ao ajuste, fizemos 2.000 novas amostras de posições e reajustamos todos os modelos comparados, mantendo cópias da mesma posição juntas. O intervalo nominal de 95% para M3 menos S foi [−0,00784, +0,00589]. Sem B ou penalização, mínimos quadrados com T isolado teve MAE 0,09183 e com F e D, 0,09242. O intervalo de ganho foi [−0,00307, +0,00161]. O modelo mais simples teve menor erro pontual inclusive que M3. Essa análise exploratória enfraquece qualquer afirmação de superioridade da soma e não estabelece equivalência. [Resultados de retreino](../../resultados/fase4/rho/retreino_exploratorio.csv)

## Outros desfechos e falhas

* **Sem ensaio da troca.** Para prever T nas 6.612 trocas, M0 obteve MAE 0,21649, M1 0,21636, M2 0,20882 e B 0,20600. O ganho de B sobre M2 foi +0,00283 [−0,00356, +0,00932]. O contexto posicional simples não demonstrou incremento seguro sobre a química. Aqui usaram-se cinco blocos de posições, sem T, F ou D como entradas.
* **McKee.** Por posição, M3 teve MAE 0,1421 e M0 0,1541. Ao reter segmentos inteiros, em somente três dobras, B chegou a 1,5729 e M3 a 1,4650, muito piores que M0 com 0,1973. A posição relativa extrapola entre faixas distantes. O ganho sobre B esconde uma falha grave perante a referência simples.
* **Estresse.** M3 teve MAE 0,3063 contra 0,4100 de B e 0,3532 da média. Em 36 trocas estruturais, acrescentar contatos piorou o MAE em 0,0342. Comparações secundárias nominais, mesmo estudo e pequena amostra.
* **Discordância.** Os maiores resíduos absolutos de M3 em Roushar foram Y178D (observado menos previsto −0,436), T4K (+0,370) e A333V (−0,369). Saturação do ensaio, diferenças de marcação e erro do modelo são explicações concorrentes. Sem Light e Dark confirmados, os perfis funcionais das trocas ficam inconclusivos. Ausência de dados não implica atividade normal.

![Concordância e discrepâncias por troca](../../resultados/fase4/rho/concordancia.png)

[Cobertura](../../resultados/fase4/rho/cobertura.csv) · [Métricas](../../resultados/fase4/rho/desempenho.csv) · [Diferenças de erro](../../resultados/fase4/rho/ganho.csv) · [Previsões por troca e partição](../../resultados/fase4/rho/predicoes.csv)

## Anterioridade e decisão editorial

Consulta dirigida PubMed em 24/12/2026 com `rhodopsin[Title] AND ("mutational scanning" OR "multiplexed" OR "high-throughput") AND (trafficking OR signaling OR activation)`, 13 registros incluindo Manian e seu preprint, Scott e Chen. Somam-se as [buscas históricas](../../descobertas/anterioridade.tsv). O teste de superfície é uma reanálise de concordância já conhecida, agora com comparação incremental e controle por posição. Não há fundamento suficiente para reivindicar novidade ou redigir um artigo multidimensional nesta edição. A [pendência de sinalização](PENDENCIAS_ACESSO.md) é decisiva para mudar essa avaliação.
