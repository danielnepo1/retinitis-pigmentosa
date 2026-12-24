# Conexões entre dados e hipóteses

## Sobreposição entre doenças

Comparamos identificadores Ensembl dos primeiros 250 e dos primeiros 100 alvos associados a cada doença no [Open Targets](https://platform.opentargets.org/). O índice de Jaccard é a interseção dividida pela união. Consultar os [3.000 registros](../outras-doencas/alvos.csv) e a [lista exata de genes](sobreposicao.csv).

| Comparador da RP | Comuns entre 250 | Jaccard entre 250 | Comuns entre 100 |
|---|---:|---:|---:|
| Stargardt | 88 | 0,214 | 41 |
| Amaurose congênita de Leber | 78 | 0,185 | 32 |
| Usher | 70 | 0,163 | 22 |
| Neuropatia óptica hereditária de Leber | 55 | 0,124 | 17 |
| Bardet-Biedl | 54 | 0,121 | 19 |
| Degeneração macular relacionada à idade | 29 | 0,062 | 6 |
| Glaucoma | 6 | 0,012 | 1 |
| Retinopatia diabética | 5 | 0,010 | 0 |
| Esclerose lateral amiotrófica | 3 | 0,006 | 1 |
| Alzheimer | 1 | 0,002 | 0 |
| Parkinson | 1 | 0,002 | 0 |

Compartilhar genes anotados pode refletir sobreposição clínica, ontologia, volume de pesquisa e fontes comuns. A pontuação da base pode reunir tipos distintos de evidência. Não calculamos significância para listas ordenadas dependentes. O caso da retinopatia diabética mostra por que não usar a sobreposição como filtro absoluto. Mesmo com zero entre os 100 primeiros, os artigos sobre TXNIP levantam uma questão sobre a identidade celular.

## Vias biológicas

Partimos dos 96 símbolos com anotação causal na seleção Orphanet. O programa compara cada via de 10 a 500 genes ao universo de símbolos disponíveis na coleção, usando a cauda superior da distribuição hipergeométrica. Ajustamos os valores de p por Benjamini–Hochberg em cada coleção inteira, incluindo interseções vazias. [Todos os 2.837 testes](vias.csv)

| Coleção Reactome | Universo | Genes RP mapeados | Vias testadas | q menor que 0,05 | Cílio | Fototransdução |
|---|---:|---:|---:|---:|---:|---:|
| Enrichr 2022 | 10.489 | 52 | 1.431 | 15 | 16 | 13 |
| MSigDB 2025.1 | 11.369 | 57 | 1.406 | 12 | 17 | 14 |

A montagem do cílio e a fototransdução aparecem nas duas primeiras posições, em ordem invertida. Na primeira coleção, esperávamos cerca de 0,92 e 0,49 gene, respectivamente, sob esse modelo de referência. A recorrência recupera biologia conhecida. As coleções usam versões da mesma fonte, portanto não são replicações independentes. Quase metade da lista não foi mapeada em cada coleção. Genes de retina bem estudados, seleção prévia da lista, vias aninhadas e símbolos históricos influenciam os resultados. Usamos as duas distribuições secundárias porque não foi possível consultar diretamente a exportação do Reactome.

## Rede de leitura

Os [253 nós](nos.csv) e [393 vínculos](arestas.csv) formam uma lista de adjacências tipadas. A chave é o tipo seguido do caractere de barra vertical e do rótulo. Importe origem e destino como texto. As relações registram a curadoria. Uma substância ligada a uma pergunta pode ser um contraexemplo. Nenhuma aresta implica ação farmacológica direta.

A [triagem de organoides](triagem.csv) e a [análise de sensibilidade](../expressao-genica/README.md) testam se sinais se repetem em outros modelos. Os [pares de símbolos](pares.csv) medem coocorrência documental, com os [limites da busca](../literatura/README.md). Os [totais da edição](contagens.json) permitem conferir os números sem abrir o painel.
