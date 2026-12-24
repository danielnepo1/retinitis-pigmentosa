# M04 e M05 • O metabolismo antecipa a perda visual?

**Os resultados não sustentam um limiar metabólico universal nem uma previsão clínica baseada na distância entre proteínas.** Nos organoides, uma regra de limiar teve erro maior que a média ao mudar de genótipo. Na rede, um sinal inicial de associação com a resposta elétrica da retina foi sensível ao corte de confiança das ligações. A diferença entre esses achados e uma medida clínica direta é fundamental para decidir o próximo teste.

![À esquerda, contrastes entre organoides PDE6B e controles em cinco idades. À direita, a relação entre proximidade na rede física e menor amplitude inicial muda com o corte entre os mesmos nove genes.](painel.svg)

[Decisões prévias à análise](desenho.md) · [Contrastes por gene](marcadores.csv) · [Testes temporais](temporal.csv) · [Proximidade por gene](distancias.csv) · [Resultados clínicos agregados](associacoes.csv)

## M04 • Um limiar comum deveria funcionar fora da série usada para encontrá-lo

A pergunta original exige séries conjuntas de **fluxo metabólico e função dos cones**, antes, durante e depois da aceleração da perda. Nenhum dos quatro conjuntos de organoides tem essas medidas em sequência. Fizemos um teste mais limitado. A expressão de genes associados ao metabolismo identifica uma mudança consistente na expressão de marcadores de cones?

Escolhemos HK2, PKM, LDHA e SLC6A6 a partir do [estudo sobre glicólise em modelos de RP e organoides USH2A](https://pubmed.ncbi.nlm.nih.gov/41569027/). PKM agrega isoformas e SLC6A6 atua no transporte de taurina. O painel de cones inclui ARR3, GNAT2, CNGB3 e PDE6C. Como contraste, incluímos RHO, SAG e PDC no painel de bastonetes. A expressão desses genes depende da maturação e da composição da cultura. PDC não é exclusivo dos bastonetes.

### Um novo conjunto temporal em PDE6B

Adicionamos [GSE141531](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141531), associado a [Gao e colaboradores](https://pubmed.ncbi.nlm.nih.gov/32211407/). Há **uma amostra por grupo em cada tempo**. Os tempos correspondem a culturas distintas de uma linhagem afetada e uma de referência. A linha do gráfico apenas conecta os contrastes observados.

| Dia do modelo | Dia do controle | Metabolismo | Cones | Bastonetes |
|---:|---:|---:|---:|---:|
| 90 | 90 | +0,261 | +0,964 | +0,499 |
| 123 | 120 | −0,411 | +0,151 | +1,138 |
| 151 | 150 | −0,451 | +1,098 | +1,453 |
| 180 | 180 | −0,113 | −0,421 | +0,239 |
| 230 | 230 | −0,651 | −0,889 | +0,551 |

Cada entrada é a mediana do módulo no contraste de RNA da linhagem afetada com a referência. Para cada gene calculamos log₂[(mediana das CPM no modelo + 1)/(mediana das CPM no controle + 1)]. CPM são contagens por milhão, calculadas com toda a biblioteca. Um número negativo pode significar menor expressão por célula, menos células de uma classe ou maturação diferente. Não estima a fração de cones perdidos.

### O que resiste a mudanças de referência?

- A mudança entre o contraste inicial e o final foi **−1,989 para os marcadores de cones em PDE6B** e **+1,032 em PRPF31** ([GSE206529](https://pubmed.ncbi.nlm.nih.gov/35974011/), dias 100 e 130, referência isogênica). A mudança é calculada por gene antes de tomar a mediana. As idades e as linhagens diferem. Em PRPF31, a diferença permaneceu negativa nos dois tempos e apenas se aproximou de zero.
- O painel metabólico teve mudança temporal de −0,784 em PDE6B e +0,137 em PRPF31. Os valores ajustados pelos demais testes foram 0,052 e 0,736. Entre os 13 contrastes metabólicos, apenas PRPF31 aos 130 dias teve q inferior a 0,05 (mediana −0,425, q = 0,034).
- Em [RP2](https://pubmed.ncbi.nlm.nih.gov/32531192/) aos 150 dias, as duas comparações compartilharam o grupo de referência. O painel metabólico ficou abaixo do controle e o de cones acima, tanto no grupo KO quanto em R120X. Em [RDH12 dominante](https://pubmed.ncbi.nlm.nih.gov/40365019/) e [recessiva](https://pubmed.ncbi.nlm.nih.gov/42884126/) o contraste dos marcadores de cones foi negativo. Os sinais metabólicos foram opostos. Para RDH12 usamos diferenças na escala VST publicada em GSE283720, preservando os controles compartilhados. A magnitude nessa escala não pode ser combinada com as razões de CPM.

**Teste de especificidade dos conjuntos de genes.** Para cada marcador, sorteamos um gene entre os 300 mais próximos em expressão na referência, excluindo os 11 marcadores. Nos contrastes temporais o pareamento considera simultaneamente os valores de início e fim. Repetimos 100.000 vezes, sem repetir um gene dentro de um conjunto. O p bilateral usa o dobro da menor cauda empírica com correção de uma contagem. Aplicamos Benjamini–Hochberg aos 39 testes, 11 contrastes de idade ou genótipo mais duas mudanças temporais, cada um em três módulos. Os percentis 2,5–97,5% em [temporal.csv](temporal.csv) descrevem o nulo de conjuntos aleatórios. Os conjuntos não são pareados por coexpressão ou tipo celular. Esses testes não medem incerteza entre pacientes, e a falta de réplicas em PDE6B impede inferência sobre a população.

### Tentativa de transferir um ponto de mudança

Após visualizar esses dados, ajustamos em PDE6B um modelo exploratório de dois níveis. Ele prevê a mediana do painel de cones pela faixa do painel metabólico medido no mesmo tempo. Testamos os pontos médios entre valores consecutivos ordenados, com dois ou mais tempos em cada lado. O critério foi minimizar o erro quadrático exigindo uma relação crescente. O ajuste usa exclusivamente os cinco pares de PDE6B. A comparação externa ao ajuste usa os dois contrastes de PRPF31 e os dois de RP2, todos em CPM e já vistos antes dessa análise adicional. A referência prevê a média do painel de cones em PDE6B para qualquer observação.

| Medida | Resultado |
|---|---:|
| Ponto de corte ajustado em PDE6B, escala log₂ | −0,262 |
| Erro absoluto médio do modelo de dois níveis em PRPF31 e RP2 | 0,609 |
| Erro absoluto médio usando apenas a média em PDE6B | 0,564 |
| Variação do corte ao retirar um marcador por vez | −0,662 a +0,056 |

O modelo de dois níveis errou mais. O resultado continuou desfavorável ao trocar a pseudocontagem de 1 CPM por 0,5 ou 5. Ao retirar HK2, o sentido da comparação mudou. O ajuste é instável e não estima antecipação temporal, fluxo energético ou um limiar de tratamento. [Todas as previsões](degrau.csv) · [Sensibilidade do erro](desempenho.csv)

## M05 • A proximidade física ajuda a prever a gravidade?

Usamos os resumos publicados de [Comander e colaboradores](https://pubmed.ncbi.nlm.nih.gov/37261916/). A [Tabela 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10445682/#T1) reúne médias basais da amplitude do eletrorretinograma (ERG) de cones em 14 grupos genéticos, com 473 avaliações no total. A [Tabela suplementar 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10445682.1/jciinsight-8-167546-s046.pdf) contém taxas de progressão para cinco dos grupos. O ERG mede resposta elétrica da retina. Uma amplitude inicialmente baixa e uma queda anual mais rápida são desfechos distintos.

| Gene | Perda média anual de amplitude remanescente a 30 Hz | Semilargura do IC de 95% em pontos percentuais |
|---|---:|---:|
| EYS | 16,0% | 2,9 |
| USH2A | 15,0% | 1,5 |
| PRPF31 | 9,6% | 2,2 |
| RPGR | 9,0% | 1,8 |
| RHO | 6,8% | 1,5 |

As taxas resumem observações de estudos de suplementação, com seleção por amplitude inicial mensurável. Não correspondem à perda de células ou a controles sem qualquer tratamento. Os braços e critérios de inclusão diferem entre análises. As estimativas históricas disponíveis para quatro genes têm possível sobreposição de participantes e diferença de critérios em RPGR. [Transcrição dos resumos clínicos usados](coorte.csv)

### Rede e testes

O [STRING 12.0](https://string-db.org/) oferece uma [rede de associações físicas humanas](https://stringdb-downloads.org/download/protein.physical.links.v12.0/9606.protein.physical.links.v12.0.txt.gz) com [símbolos proteicos](https://stringdb-downloads.org/download/protein.info.v12.0/9606.protein.info.v12.0.txt.gz). As ligações podem representar participação no mesmo complexo e não revelam direção causal. A rede agrega tecidos e pode favorecer proteínas mais estudadas. Pareamos por símbolo unívoco, sem substituir genes não mapeados por proteínas vizinhas. Entre os sete símbolos ausentes ou ambíguos, cinco são RNAs nucleares sem produto proteico.

Para cada proteína, usamos a média dos inversos do número mínimo de ligações até as proteínas de referência na componente principal. Valores altos correspondem a maior proximidade. A lista foi restrita às âncoras disponíveis. H01 perdeu NXNL1 e LDHB e o módulo metabólico M04 perdeu SLC6A6. O índice de H01 cobre BSG, SLC2A1 e TXNIP. O de M04 cobre HK2, PKM e LDHA. [Todas as âncoras](ancoras.csv) · [96 genes nos dois cortes](distancias.csv)

| Corte da rede | Genes do atlas na componente principal | Grupos com ERG inicial | Grupos com taxa de queda | Correlação com menor ERG inicial para M04 |
|---|---:|---:|---:|---:|
| 400 | 74 de 96 | 12 de 14 | 4 de 5 | +0,579 |
| 700 | 52 de 96 | 9 de 14 | 4 de 5 | +0,004 |

**Um sinal que não se sustentou.** Para M04 no corte 400, o p bruto foi 0,053 e q = 0,863. A faixa de 95% por reamostragem dos 12 genes foi de −0,12 a +0,94. Ao restringir ambos os cortes aos mesmos nove genes, a correlação ainda passou de +0,699 para +0,004. A mudança das ligações influencia o resultado mesmo mantendo os genes fixos.

O controle positivo, proximidade de GNAT1, CNGA3, GRK1 e GNGT1 em genes anotados como “Sinal luminoso”, deu correlações de +0,486 e +0,593 nos dois cortes (p empírico próximo de 0,00001). Recuperar esse agrupamento conhecido não demonstra capacidade prognóstica.

**Especificação estatística.** Testamos Spearman entre proximidade e amplitude inicial com sinal invertido, declínio anual e declínio histórico, usando valores maiores para maior perda. As permutações foram bilaterais, exatas para até oito genes e com 100.000 sorteios para os demais, aplicando a correção de uma contagem em Monte Carlo. Os 24 testes clínicos formam uma família de Benjamini–Hochberg. Nenhum atingiu q inferior a 0,05. Com quatro genes restam apenas 24 ordenações possíveis. Os dois controles são relatados separadamente. Em análise posterior, reamostramos com reposição as linhas dos genes 10.000 vezes e registramos os percentis entre amostras de correlação definida. O compartilhamento de mecanismos entre genes limita a interpretação de todas essas medidas. [Testes](associacoes.csv) · [Robustez e reamostragem](robustez.csv)

### Validação interna por gene omitido

Para a amplitude inicial, no corte 400, ajustamos uma regressão ridge com idade média e logaritmo de um mais o número de conexões da proteína. Adicionamos separadamente a proximidade a cada módulo. A padronização usa apenas os genes de treino e a penalidade quadrática é fixa em 1 com intercepto livre. Retivemos um gene inteiro a cada rodada. Cada média por gene tem peso igual.

| Modelo | Erro absoluto médio em µV |
|---|---:|
| Idade e número de conexões | 2,590 |
| Acrescentar H01 | 2,574 |
| Acrescentar H03 | 2,774 |
| Acrescentar H06 | 2,381 |
| Acrescentar M04 | 2,026 |

A aparente redução de erro com M04 é exploratória, em 12 genes de uma só publicação. O corte mais exigente ficou abaixo do mínimo de 10 genes definido para previsão. A identidade do gene não pôde servir de preditor comparável com apenas uma observação por gene. Os resultados não estabelecem que a rede supere um modelo genético clínico. [Previsões individuais por grupo](predicao.csv)

## Decisão de pesquisa

Para M04, o teste de maior valor seria reanalisar dados que combinem fluxo energético e função de cones medidos repetidamente nas mesmas unidades biológicas, com outras linhagens e estágios comparáveis. Para M05, o teste mais informativo exigiria uma coorte independente, várias pessoas por genótipo, mensuração basal e repetida, ajuste para estágio e comparação com a informação do genótipo e do tempo implícito inicial do ERG. Nenhum dos sinais atuais justifica mudar uma opção de tratamento.

## Reprodução

Com Python 3.12, NumPy e SciPy nas [versões da análise](../../scripts/requirements.txt), execute nesta pasta. O primeiro comando verifica as tabelas sem rede. Os demais refazem a análise a partir das fontes públicas.

```sh
python3 verificar.py
python3 m04.py
python3 m05.py
python3 sensibilidade.py
python3 figura.py
python3 verificar.py --matrizes
```

A semente base é 20261224. As URLs e os valores SHA-256 estão em [fontes.py](fontes.py) e nos manifestos de [organoides](../../expressao-genica/geo.csv) e [RDH12](../../expressao-genica/rdh12_fontes.csv). A fonte adicional é a [matriz de contagens de GSE141531](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE141nnn/GSE141531/suppl/GSE141531_PDE6B_retinal_organoid_ref_trans_full_table.txt.gz). A tabela clínica de entrada é manual, com as duas tabelas de origem indicadas acima. Os dados brutos baixados ficam fora do repositório, na pasta irmã `redescache`. Os programas reaproveitam matrizes idênticas da fase 2 quando disponíveis. Nenhum arquivo individual de pacientes é necessário.
