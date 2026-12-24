# Método das simulações

[Resultados e interpretação](README.md) · [Fontes e hipóteses iniciais](../hipoteses/README.md)

## 1. Modelo de estresse

A pergunta é condicional. Dadas trajetórias hipotéticas e relações entre mecanismos, quais suposições mudam a direção do efeito? As unidades do índice funcional são abstratas. As taxas simuladas e as escalas de atividade **não foram estimadas em pacientes**. Faltam dados de efeito e segurança específicos para identificar um modelo causal humano. Evitamos usar um ensaio de outra doença como estimativa de resposta em RP.

A cada sorteio, iniciamos cinco estados entre 0 e 1. B representa reserva de bastonetes, C reserva de cones originais, E epitélio pigmentar, G suporte glial e I circuito interno. Cada estado segue uma distribuição uniforme entre os limites abaixo. Esses intervalos e todos os coeficientes deste modelo são escolhas exploratórias para testar dependências e mudanças de direção. Não definem estágios clínicos.

| Estado inicial | B | C | E | G | I |
|---|---|---|---|---|---|
| Inicial | 0,65–0,95 | 0,80–0,99 | 0,80–1 | 0,80–1 | 0,90–1 |
| Intermediário | 0,15–0,55 | 0,40–0,80 | 0,55–0,95 | 0,60–0,95 | 0,70–0,98 |
| Avançado | 0–0,10 | 0,01–0,20 | 0,20–0,70 | 0,30–0,85 | 0,30–0,90 |

A escala de perda k varia uniformemente de 0,03 a 0,16 por ano. Cinco pesos w seguem Dirichlet(1,1,1,1,1), somando um. A amplitude A vale 0,5 se o mecanismo está em avaliação e zero caso contrário. A indicação A1, por exemplo, refere-se ao braço H01. Cada variável de atividade em minúsculas na tabela é uniforme de zero a um, independente na entrada. A mesma amostra é reutilizada entre braços, tempos e contrafactuais. O modelo admite heterogeneidade sem tentar reproduzir a frequência dos genótipos na população. Cada braço pressupõe elegibilidade biológica e suficiente viabilidade do tecido. Avaliá-lo em outros estágios testa o limite matemático.

| Componente | Equação implementada | Fundamento da pergunta |
|---|---|---|
| h1 | A1 × [1 − (1−glicose)(1−lactato)] | Disponibilidade alternativa de [glicose](https://pubmed.ncbi.nlm.nih.gov/25957687/) e [lactato](https://pubmed.ncbi.nlm.nih.gov/33847261/) |
| h2 | A2 × (2 × papel_glial − 1) | [Sinalização de STAT3](https://pubmed.ncbi.nlm.nih.gov/41992230/) com [efeitos que dependem do contexto](https://pubmed.ncbi.nlm.nih.gov/34265077/) |
| h3 | A3 × nad | Estresse dependente de [SARM1](https://pubmed.ncbi.nlm.nih.gov/32312889/) e [NMNAT1](https://pubmed.ncbi.nlm.nih.gov/33107823/) |
| h4 | A4 × trafego × (2 × estabilidade − 1) | [Instabilidade residual de P23H](https://pubmed.ncbi.nlm.nih.gov/28065882/) |
| h5 | A5 × rna × proteina | [RNA alterado e proteína residual de USH2A](https://pubmed.ncbi.nlm.nih.gov/33895329/) |
| h6 | A6 × (1 − 2 × ferro) | [Proteção por NRF2](https://pubmed.ncbi.nlm.nih.gov/33491671/) e [contexto de MERTK](https://pubmed.ncbi.nlm.nih.gov/41848364/) |
| h7 | A7 × cng × parp | [Dependência da via de PARP em relação ao canal](https://pubmed.ncbi.nlm.nih.gov/35327647/) |
| glia efetiva | L = G × (1−A8 × custo_glia), S = limitar L + h2(1−L) a [0,1] | [Barreiras à regeneração](https://pubmed.ncbi.nlm.nih.gov/40133314/) e possível perda de suporte |
| reposição pela glia | U8 = A8 × G × destino × conexao × (1−exp(−t/2)) | [Neurônios derivados de glia em modelos animais](https://pubmed.ncbi.nlm.nih.gov/28746305/) |
| enxerto | U9 = A9 × sobrevida × conexao × (1−exp(−t/2)) | [Sobrevida observada](https://pubmed.ncbi.nlm.nih.gov/38065067/) e [problema de inferir integração](https://pubmed.ncbi.nlm.nih.gov/38486269/) |
| sinal assistido | U10 = A10 × conversao × banda ÷ (1+ruido) | [Sinalização retinoica](https://pubmed.ncbi.nlm.nih.gov/39060177/) e [optogenética](https://pubmed.ncbi.nlm.nih.gov/42842903/) |

O lado biológico dessas relações tem fontes. As equações de resposta, pesos, efeito máximo e pontos de inversão são hipóteses de trabalho. Por exemplo, o sinal de h4 se inverte em 0,5 por escolha do modelo. Não se mediu um limiar de estabilidade de 50%. O parâmetro nad é a fração hipoteticamente modificável da contribuição de NAD. Não medimos a concentração de NAD em cones.

### Dinâmica e desfecho

A cada passo semestral, integramos dX/dt = −rX × X por exponencial, congelando os estados iniciais do passo nos riscos abaixo. Em cada perfil temporal, a amplitude é avaliada no meio do passo para as perdas e no instante de avaliação para U8, U9 e U10.

```text
m = (1 − B)(1 − h1)
d = (0,25 + 0,75 m)(1 − h3)
o = [0,5(1 − B) + 0,5(1 − E)] × (1 − h6)
rB = k [1 + 0,25(1 − E)] × (1 − h4)(1 − h5)(1 − h7)
rC = k [w1(1 − h5) + w2 m + w3 d + w4 o + w5(1 − S)]
rE = 0,4 k (1 − h6)
rG = 0,25 k (1 − B)
rI = 0,2 k (1 − C) + custo
X(t + passo) = X(t) exp(−rX × passo)
F = C + (1 − C)(U8 + U9)
Y = 100 I [F + (1 − F) U10]
```

F representa a reserva com os equivalentes funcionais de reposição. H08 e H09 não são combinadas entre si. U10 modela sinal assistido sem criar células. A redução do espaço disponível para U10 quando F aumenta gera uma interação negativa mesmo sem incompatibilidade biológica. As variáveis de reposição não realimentam os riscos das células originais. Não simulamos transmissão sináptica individual nem a experiência visual de uma pessoa.

Os perfis são ação persistente, transitória com A(t) = A(0) × 2^(−t/2), persistente com custo adicional de 0,02 por ano em rI por componente, e nula com amplitude e custo iguais a zero. Calculamos Y após 1, 5, 10 e 20 anos simulados. As curvas longas são extrapolações de relações hipotéticas.

## 2. Incerteza, pares e sensibilidades

- Monte Carlo com gerador NumPy PCG64, semente 533561. Começamos com 10 mil sorteios por estágio e perfil. Quando o maior erro padrão da média de diferença ou interação ultrapassa 0,10 ponto, recalculamos com 40 mil e, se necessário, 100 mil. O perfil inicial com custo exigiu 40 mil. O maior erro da grade final foi inferior a 0,07 ponto. O controle trata da precisão numérica da média, sem validar o modelo.
- Em [cenarios.csv](cenarios.csv), a diferença por sorteio é Δ = Y com ação − Y sem ação. Em [interacoes.csv](interacoes.csv), é ΔAB − ΔA − ΔB. Cada comparação é pareada no mesmo sorteio. A primeira tabela inclui também os braços combinados. A grade principal totaliza 2.250.000 avaliações de braços ao longo do tempo, com reúso dos sorteios. Não são observações independentes.
- `p025` e `p975` são os quantis de 2,5% e 97,5%. `positivo` e `negativo` são frações com diferença maior que 10⁻¹⁰ ou menor que −10⁻¹⁰. Um efeito positivo em todo o espaço amostrado pode decorrer da própria equação. `supera_melhor` é a fração em que o par supera ambos os componentes isolados. `referencia` e `com_acao` descrevem as medianas dos braços, `delta_cones` e `delta_bastonetes` são mudanças medianas em escala de 0 a 1 e `delta_reposicao` é a mediana de F−C. `margem_anual` é a mediana de ln(Y com ação ÷ Y sem ação)/t, a taxa contínua adicional que anularia a vantagem. Valor negativo indica desvantagem.
- [sensibilidade.csv](sensibilidade.csv) mede correlações de postos de Spearman e medianas condicionais nos quartis extremos dos estados iniciais, escala de perda e atividades específicas. Inclui cenários persistentes de 5 e 20 anos. Essas associações descrevem as equações e distribuições escolhidas.
- [alternativas.csv](alternativas.csv) usa 10 mil sorteios por estágio, perfil persistente. Comparamos sete alternativas separadas com a referência. O passo trimestral mudou as medianas em menos de 0,043 ponto. Variamos A para 0,25 e 0,75, multiplicamos rC por 1+(1−C), exigimos glicose e lactato simultâneos em h1 pelo produto das atividades, substituímos m por 1−B em d para tornar NAD independente do efeito de H01 e usamos Y = 100 I × mínimo[1, F + (1−C) U10] para retirar a sobreposição até o teto.

## 3. Comparações com dados reais

**Taxas de perda.** [taxas.csv](taxas.csv) transcreve os percentuais anuais de perda publicados para [PRPF31](https://pubmed.ncbi.nlm.nih.gov/30582903/), [RHO](https://pubmed.ncbi.nlm.nih.gov/12202526/), [USH2A](https://pubmed.ncbi.nlm.nih.gov/40157442/) e [cinco grupos genéticos na tabela suplementar 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10445682.1/jciinsight-8-167546-s046.pdf) de [PMID 37261916](https://pubmed.ncbi.nlm.nih.gov/37261916/). A última fonte reanalisa coortes de ensaios, sem restringir a controles. Não combinamos coortes nem tratamos medidas simultâneas como réplicas.

Para cada medida isolada, normalizamos o início para 100 e aplicamos R(t) = 100 × (1−r)^t com r igual à taxa em fração. Este é um cenário de perda proporcional constante. Onde há IC de 95%, usamos uma verossimilhança normal aproximada com desvio (limite superior − inferior)/3,92 e distribuição a priori uniforme de zero a um. Simulamos diretamente a posterior truncada com 100 mil amostras e semente 533563. A incerteza representa a taxa média publicada, sem modelar variação individual. Onde falta IC, mostramos só o cenário pontual.

Em [projecoes.csv](projecoes.csv), `ganho25` é o contraste se a taxa contínua −ln(1−r) fosse 25% menor, mantendo a escala original da medida relativa. Para a meta ilustrativa de cinco pontos adicionais, a redução contínua mínima em fração é 1 − ln[(R+5)/100] / ln(R/100). Quando R > 95 a meta é impossível apenas retardando a perda. A mediana e os quantis percentuais consideram somente os sorteios viáveis. Não convertemos campo visual, amplitude de ERG ou área de zona elipsoide uns nos outros nem inferimos a contagem de cones a partir dessas medidas.

**Misturas em H02.** [confrontar.py](confrontar.py) usa medianas em CPM do [atlas celular](../expressao-genica/expressao.csv) como perfis fixos para G, a classe glial, e O, uma segunda classe. Para o gene j e fração p de RNA glial, Xj(p) = p Gj + (1−p) Oj. Usamos a razão bruta de medianas do [organoide](../expressao-genica/modelos.csv) para CLRN1, F, sem pseudocontagem. Resolvemos X(p1) = F X(p0) para todas as frações iniciais permitidas. A razão correspondente de STAT3 é uma função linear fracionária. Avaliá-la nos extremos fornece seus limites. Compatibilidade significa apenas que a razão observada de STAT3 cabe nesse intervalo. Não há ajuste de maturação, erro de medição ou composição multiclasse.

**Ensaio funcional em H04.** Os [agregados](rho_frequencias.csv) derivam da [tabela suplementar 1 de Manian e colegas](https://github.com/octantbio/rho-dms/blob/824c066e9130ae921c8d0bd80c34f12050a6cef8/paper/supplementary-table-1.csv), [artigo](https://pubmed.ncbi.nlm.nih.gov/42525778/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Entre 6.612 substituições de aminoácidos, selecionamos a marca Pathogenic na coluna ClinVar com uma estrela, conforme o recorte dos autores. Repetimos para escore composto abaixo de 0,50, 0,70, 0,80 e sem corte. Calculamos a distribuição agrupada da diferença entre YC-001 e veículo, limitada ao intervalo [0,1] e arredondada a centésimos. Isso representa apenas a parte positiva da resposta e perde informação. Selecionar pelo escore inicial que incorpora o mesmo ensaio pode enviesar a mudança. A significância indicada pelos autores aparece em coluna própria e não foi usada para excluir variantes. Sorteamos 10 mil diferenças com reposição por recorte, pesos iguais por variante, semente 533565. Substituímos apenas trafego em H04 e variamos estabilidade no cenário intermediário persistente de cinco anos. As frequências não representam a prevalência de alelos.

**Controles.** [controles.csv](controles.csv) verifica a leitura dos contrastes de [jCell](https://clinicaltrials.gov/study/NCT03073733), [RPE65](https://pubmed.ncbi.nlm.nih.gov/28712537/) e [valproato](https://pubmed.ncbi.nlm.nih.gov/29879277/) pelos intervalos originais. Os intervalos normais simétricos reconstruídos são diagnósticos de aproximação. Em [XIRIUS](https://clinicaltrials.gov/study/NCT03116113), reconstruímos 2/9, 3/8 e 2/8 a partir dos [resultados da parte 2](../dados/valores_por_grupo.csv). Comparamos os dois braços ativos ao controle em pontos percentuais usando posterior Beta(k + 0,5, n − k + 0,5) para cada proporção, com 100 mil amostras e semente 533564. `estimativa` é a mediana do contraste nessa análise, diferente das estimativas publicadas nos demais controles. Ambos os intervalos de credibilidade incluem zero. O exercício não substitui a análise oficial nem constitui validação prospectiva do modelo. [series.csv](series.csv) descreve proporções com intervalos binomiais exatos bilaterais de Clopper–Pearson em [H09](https://pubmed.ncbi.nlm.nih.gov/38065067/) e [H10](https://pubmed.ncbi.nlm.nih.gov/42842903/).

## 4. Prioridade de pesquisa

A classificação é editorial, com [notas e razões](criterios.csv). Em cada eixo, o índice é a soma das notas ponderadas dividida por quatro, expressa em pontos de 0 a 100. As hipóteses comparadas por eixo foram determinadas pelo tipo de mecanismo. O tamanho de Δ não alimenta diretamente a nota.

| Critério | Peso | Como ler as notas de 0 a 4 |
|---|---:|---|
| Evidência funcional | 25% | Ausente, molecular ou estrutural, função animal, função humana exploratória, função humana confirmada em comparação controlada. Considera a linha de investigação, sem atribuir eficácia comprovada ao mecanismo proposto. |
| Proximidade da causa | 20% | Contorno ou reposição, via secundária compartilhada, ramo patológico específico, proteína causal ou transcrito específico do alelo elegível. A nota máxima em RNA não denota correção permanente. |
| Durabilidade | 15% | Sem estimativa humana comparável de persistência do benefício proposto. |
| Segurança | 15% | Sem estimativa comparável de segurança de cada mecanismo na população-alvo. Eventos conhecidos permanecem explícitos. |
| Robustez | 15% | Ausente, direção incerta, resultados convergentes dentro do programa, convergência entre estudos experimentais, confirmação clínica independente. Limitada a 1 se menos de 75% dos sorteios forem positivos em qualquer cenário persistente alternativo ou de referência aos cinco anos, exceto o passo trimestral. Usamos estágio intermediário para H01–H07 e avançado para H08–H10. É um filtro de instabilidade definido para este exercício, sem interpretação clínica. |
| Abrangência teórica | 10% | Indefinida, variantes específicas, subgrupo genético, vários mecanismos genéticos, ou potencial independente do gene se ainda houver o tecido necessário. |

Os dois critérios sem estimativa recebem limites de 0 a 4. Os 30 pontos de amplitude resultantes representam ignorância. Não presumimos segurança nem benefício persistente. A ordem condicional assume igualdade desses dois critérios entre linhas. Para sensibilidade, sorteamos 100 mil vetores de pesos de uma Dirichlet com concentração total 20 e as médias acima, semente 533562. Em [prioridades.csv](prioridades.csv), `top_lacunas_iguais` é a fração de perfis em que a hipótese lidera se as duas lacunas forem iguais. Em `top_min`, ela recebe o pior valor nas lacunas e todas as concorrentes o melhor. Em `top_max` ocorre o inverso. Não são probabilidades de sucesso de uma terapia. O exercício não avalia possíveis erros nas demais notas.

## 5. Reprodução local

Python 3.12 com NumPy 2.3.5 e SciPy 1.17.0. A partir da raiz, com asserções habilitadas e sem rede, execute os comandos abaixo.

```sh
python3 simulacoes/modelo.py
python3 simulacoes/ancoras.py
python3 simulacoes/confrontar.py
python3 simulacoes/priorizar.py
python3 simulacoes/verificar.py
```

Para reextrair as frequências originais de H04, use a tabela suplementar 1 no argumento `--fonte-rho` de `confrontar.py`. O programa verifica seu SHA-256. Os testes cobrem invariância sem efeito, dependência do circuito interno, restrições causais, estabilidade numérica, integridade das grades, recálculo das projeções e sensibilidade de pesos. Não são testes de eficácia clínica.
