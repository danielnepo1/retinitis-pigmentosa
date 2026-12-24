# M02 · A tradução deixa uma assinatura?

O ribossomo lê o RNA mensageiro em trincas chamadas códons. Uma variante herdada já está presente no DNA antes dessa leitura. O que podemos investigar aqui é se a localização das variantes acompanha determinadas combinações de códons. As bases disponíveis não mostram o movimento dos ribossomos.

## Comparação

Para cada gene codificante, estimamos o uso relativo de cada códon entre os sinônimos nos outros 90 genes do atlas. Somamos uma unidade por códon e calculamos **−log₂ do uso relativo**. Um número positivo representa uso menor que a média dos sinônimos nesse conjunto específico. Usamos o transcrito de referência, sem pesos de expressão.

Para uma posição i, comparamos a média de i+30 até i+50 com a média de i−50 até i−30, inclusive. As duas janelas precisam estar completas. A coluna `pausa` em [pares.csv](../dna/pares.csv) representa essa diferença. `codon` mede a mudança de uso no próprio códon mutado. `juncao` registra as três bases exônicas mais próximas de uma borda interna e `terceira` indica a terceira base do códon.

| Medida | Pares | Diferença entre RP e referência | q |
|---|---:|---:|---:|
| Assimetria das janelas | 385 | +0,00087 | 0,978 |
| Mudança local de uso | 480 | +0,01536 | 0,857 |
| Proximidade de junção | 480 | +2,08 pontos percentuais | 0,261 |
| Terceira base do códon | 480 | −2,29 pontos percentuais | 0,261 |

A proximidade de junção mostrou diferença de 5,49 pontos percentuais nos três genes iniciais, q = 0,0366, e zero nos 43 restantes. A assimetria mudou de sinal. **Não apareceu um padrão reproduzível de uso de códons.** Não há estimativa direta de velocidade de tradução, de estrutura local do RNA ou de splicing aberrante. Os cinco RNAs nucleares não codificantes continuam no atlas de variantes e ficam fora desta análise.

Uma verificação direta exigiria dados de ocupação ribossomal em fotorreceptores, expressão e isoformas no mesmo material, além de controles de cobertura e maturação. Códons raros no conjunto de genes estudado podem ser comuns na retina.

[Tabela completa, com painéis alternativos](traducao.csv) · [Método e ajustes estatísticos](../README.md)
