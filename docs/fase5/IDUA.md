# IDUA · onde a medida de proteína perde informação

**Uma proteína cataliticamente competente pode coexistir com processamento anormal do transcrito.** Na série de Lin, c.298A>G ilustra a perda de informação ao examinar somente o produto de uma sequência codificante. O teste adicional desta fase investigou uma explicação distinta para a vulnerabilidade da retina, a expressão preferencial em fotorreceptores humanos saudáveis. A preferência não foi consistente nos bastonetes. [Protocolo](PROTOCOLOS/IDUA.md) · [Lin, texto integral e suplementos](https://pmc.ncbi.nlm.nih.gov/articles/PMC13856387/)

## Curadoria e discordâncias verificáveis

IDUA estava ausente dos 96 genes do atlas. A [extensão](../../atlas-mutacional/extensao-fase5.csv) registra associação de RP a genótipos bialélicos hipomórficos, com espectro sistêmico variável. Os totais da extração histórica de ClinVar continuam 96 genes, 73 no filtro estrito e 480 pares. Inserir IDUA nesse denominador exigiria repetir a coleta com os filtros históricos. [Ensembl](https://www.ensembl.org/Homo_sapiens/Gene/Summary?g=ENSG00000127415)

A série reúne 14 pessoas de 12 famílias recrutadas pela manifestação ocular. **Sete das nove com investigação sistêmica abrangente** não tinham sinais compatíveis com MPS I na última avaliação. Separadamente, nove tiveram dosagem em leucócitos com atividade reduzida e detectável. Os denominadores não autorizam presumir as mesmas pessoas. Seleção oftalmológica, idade e duração do acompanhamento limitam a interpretação de isolamento retiniano. O estudo não estima penetrância.

A [submatriz de 14 alelos](../../resultados/fase5/idua/variantes.csv) cobre as 12 variantes da série e dois comparadores da tabela 2. O contexto fenotípico é da série bialélica. Célula vazia significa dado ausente, sem quantificação ou com identidade duvidosa. A atividade específica relativa (RSA) é a atividade relativa dividida pela abundância relativa em células HEK293 sem IDUA endógena. A figura 2A apresenta médias de RSA e a 2B um blot representativo. Não multiplicamos essas duas colunas para inferir atividade individual. O suplemento S4 mostra três conjuntos para seis construções.

| Observação | Consequência para a hipótese |
|---|---|
| Arg100Gly tem RSA 133,36% do WT no sistema codificante. A figura reaproveita o ensaio de Yu. | Esse resultado não resolve o processamento do precursor de RNA. No sangue, a leitura longa por alelo revelou predomínio de salto do exon 2 e apenas cerca de 1,3% de leituras canônicas confirmadas. A fração deriva de um ensaio de amplicon em uma fonte, sem estimativa equivalente para a retina. |
| Asp349Tyr tem abundância de 71% no blot, com processamento semelhante ao WT e atividade indetectável no ensaio. Arg383His tem 23% de abundância e RSA de 0,60%. | Abundância e atividade específica medem limitações diferentes. Os valores celulares e os de leucócitos têm unidades e denominadores distintos. |
| Gly197Ala tem RSA próxima ao WT, com alteração de splicing apenas prevista. | É candidata a testar processamento do RNA. A hipótese específica enfraquece se o transcrito endógeno for processado normalmente em contexto informativo. |
| A discussão inclui Pro533Gln entre as variantes de baixa RSA. A figura 2A mostra Pro533Arg. Yu tabela 1 liga 0,65% a c.1598C>G, enquanto a série descreve c.1598C>A. | Mantivemos em branco a estimativa para Gln. Atribuir o valor da variante Arg à da série misturaria alelos. |

A tabela de Yu já identificava uma possível alteração de splicing em Arg100Gly. A evidência adicional de Lin é a análise do transcrito, com autores e medições parcialmente compartilhados. A ficha pública ClinVar VCV002058952 refere-se a MPS I e registrava significado incerto, avaliação de 15/12/2025. A classificação da publicação para o fenótipo investigado e essa ficha têm escopos e datas diferentes. A frequência populacional indicada por Lin usa gnomAD v4. Não inferimos segregação, penetrância nem reclassificação clínica a partir de frequência ou de um limite de RSA. [Yu, tabela 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11659309/) · [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/variation/2058952/) · [Lin](https://pubmed.ncbi.nlm.nih.gov/42838055/)

## Novo contraste por doador

Reprocessamos sete matrizes CELLxGENE de retina humana saudável, 105.073 células no total, três doadores em Menon e sete em Yan. Verificamos os hashes, o símbolo e o identificador Ensembl, a integralidade dos UMI e a identidade das classes. Agregamos contagens por doador e classe usando a biblioteca completa. A comparação pareada é a mediana de log₂ [(CPM da classe + 1)/(CPM de bipolares + 1)] entre doadores elegíveis, sem teste por célula. A classe bipolar é uma referência próxima no circuito. [Arquivos](../../expressao-genica/matrizes.csv) · [Menon](https://pubmed.ncbi.nlm.nih.gov/31653841/) · [Yan](https://pubmed.ncbi.nlm.nih.gov/32555229/)

| Estudo · pelo menos 20 células por classe | Bastonetes | Cones |
|---|---|---|
| Menon | −0,117, 1/3 acima de bipolares | +1,158, 2/3 acima |
| Yan | 0,000, 3/7 acima e um par de zeros | +0,289, 3/6 acima |

![Medianas, amplitudes e pares de IDUA](../../resultados/fase5/idua/por_classe.png)

Com 50 células, a estimativa de bastonetes muda para +0,082 em Yan, com cinco pares. Na periferia, ambas as medianas de bastonetes são negativas com o filtro inicial, mas restam dois pares em Yan e menos de dois com o filtro mais estrito. RHO foi maior em bastonetes e ARR3 em cones frente às bipolares em todos os pares elegíveis no recorte principal. ARR3 também foi alto em bastonetes frente a bipolares. Contaminação, captura, anotação e expressão em outras classes são alternativas. [Contrastes completos](../../resultados/fase5/idua/contrastes.csv) · [Expressão e detecção](../../resultados/fase5/idua/classes.csv)

IDUA é raro. A mediana da detecção celular em bastonetes foi 0,31% em Menon e 0% em Yan. Em Yan, micróglia e astrócitos apresentaram medianas de 6,15 e 5,17 CPM. O suporte de Menon para micróglia foi insuficiente. As bibliotecas de Yan incluem seleção celular e versões distintas da química 10x. O pareamento por doador não elimina esse viés. Os atlas não testam diretamente o epitélio pigmentar (EPR), a carga de glicosaminoglicanos ou a atividade da enzima. Expressão alta ou baixa isolada é insuficiente para ordenar vulnerabilidade.

## Onde testar seletividade

Casos publicados fora da série descrevem RP pericêntrica com MPS I atenuada e comprometimento retiniano sem opacidade corneana. A possibilidade de sobreposição impede ampliar o denominador. Um modelo murino de MPS I mostra perda progressiva de fotorreceptores e alterações corneanas. A convergência sustenta o envolvimento retiniano, com evidência insuficiente de seletividade permanente. [Chattannavar](https://pubmed.ncbi.nlm.nih.gov/42161901/) · [Miltich · PMID 42246377](https://doi.org/10.1080/13816810.2026.2684736) · [Gonzalez · PMID 31925897](https://doi.org/10.1111/ceo.13713)

CLN3 oferece uma hipótese concorrente de perda de fotorreceptores mediada em parte pelo EPR. Em PPT1 há dano em múltiplas classes. Para IDUA, comparar processamento alélico, enzima ativa, carga de substrato e função em fotorreceptores e EPR de origem comparável distinguiria dependência intrínseca de uma deficiência do tecido de suporte. Os modelos de CLN3 relacionados contam como uma linha de trabalho para essa extrapolação. [Matriz lisossomal](../../resultados/fase5/idua/comparadores.csv) · [Han 2024 · PMID 39535788](https://doi.org/10.1167/iovs.65.13.23) · [Han 2026 · PMID 42647598](https://doi.org/10.1126/scitranslmed.ady7616) · [Atiskova · PMID 31578378](https://doi.org/10.1038/s41598-019-50726-8)
