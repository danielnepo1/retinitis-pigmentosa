# A escolha dos pares altera os resultados?

**Análise de sensibilidade pós-hoc.** Em 500 novos pareamentos, as quatro diferenças médias entre as variantes missense associadas à RP no recorte estrito e as variantes raras do gnomAD foram positivas em todas as repetições. Isso ocorreu no conjunto de 480 pares de 46 genes, no grupo de descoberta (182 pares de RHO, USH2A e EYS) e na reserva (298 pares).

| Diferença média por par, RP menos gnomAD | Original | Mediana dos 500 | Percentis 2,5 a 97,5 |
|---|---:|---:|---:|
| Distância de Grantham | 21,97 | 22,47 | 19,21 a 26,43 |
| Mudança de classe de carga, pontos percentuais | 13,96 | 13,33 | 10,10 a 16,98 |
| Mudança absoluta de hidropatia | 0,621 | 0,641 | 0,492 a 0,792 |
| Troca envolvendo cisteína, pontos percentuais | 9,38 | 9,58 | 7,29 a 11,67 |

O [CSV completo](repareamento.csv) registra carga e cisteína como diferenças de proporções. Os percentis descrevem apenas a variação do pareamento. Não estimam a incerteza populacional nem fornecem novos testes de significância.

## Distâncias na proteína

Nos oito genes com pelo menos dez pares, ordenamos as posições dos aminoácidos em cada grupo, mantendo empates. Calculamos a média de `ln(1 + distância entre posições consecutivas)` e subtraímos a média do gnomAD da média de RP. Valores negativos indicam menor espaçamento nessa escala.

- CRB1, EYS, PRPH2, RHO e USH2A tiveram diferença negativa nos 500 pareamentos.
- PDE6B e NR2E3 mantiveram essa direção em 497 e 496, respectivamente.
- ABCA4 teve a maior sensibilidade à escolha dos pares. Em 481 repetições a diferença foi negativa e em 19 foi positiva. A faixa entre percentis foi de −0,344 a +0,037.

Essas medidas descrevem variantes catalogadas. A estabilidade do sinal não elimina viés de classificação, de cobertura ou de seleção das variantes. Um comparador raro pode ser patogênico. A análise não representa uma sequência temporal de mutações nem mede resposta a tratamento.

## Reprodução

Na raiz do repositório, após gerar o atlas e os testes principais, execute `python3 -B padroes-matematicos/dna/reparear.py` com NumPy e o cache local original em `../fase3cache`. O [script](reparear.py) verifica as somas SHA-256 dos arquivos gnomAD usados, os tamanhos dos conjuntos, os identificadores dos [pares principais](pares.csv) e as 20 estatísticas originais em [testes.csv](testes.csv) e [espaco.csv](espaco.csv).

Cada repetição reutiliza a função de [pareamento do atlas](../../atlas-mutacional/pares.py), sem reposição dentro do gene e mantendo a troca nucleotídica e o contexto CpG. A semente é `fase3:<gene>:principal-repareamento-<i>`, com i de 1 a 500. Variam a ordem das duas listas e, se houver escassez de comparadores, quais variantes de RP entram. A média conjunta dá o mesmo peso a cada par. Os quantis usam interpolação linear e excluem o sorteio original.
