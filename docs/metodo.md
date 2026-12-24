# Como a base foi construída

Coleta em **24/12/2026**, horário UTC. Dados públicos agregados. A busca no PubMed e no ClinicalTrials.gov foi complementada com as APIs públicas para processamento em lote. Os critérios abaixo permitem reproduzir as contagens a partir dos arquivos entregues. Os serviços vivos podem alterar registros ou associações em uma nova consulta.

## Literatura

A consulta principal do [PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=retinitis+pigmentosa) usou o mapeamento automático de termos e duas janelas de entrada para evitar o limite de 9.999 identificadores do ESearch. O limite temporal efetivo é a consulta, mesmo quando a janela indica o ano inteiro.

| Consulta executada | PMIDs recuperados |
|---|---:|
| `retinitis pigmentosa AND 1800:2015[edat]` | 9.972 |
| `retinitis pigmentosa AND 2016:2026[edat]` | 6.617 |
| `("rod cone dystrophy"[tiab] OR "rod-cone dystrophies"[tiab] OR "Usher syndrome"[tiab] OR RPE65[tiab] OR RPGR[tiab] OR USH2A[tiab]) NOT (retinitis pigmentosa)` | 1.970 |
| Referências recuperáveis de Orphanet e ClinicalTrials.gov ainda sem entrada nas buscas anteriores, inclusive de contexto | 270 |
| **Total após conferência por PMID** | **18.829** |

A primeira expressão foi traduzida pelo PubMed como `"retinitis pigmentosa"[MeSH Terms] OR ("retinitis"[All Fields] AND "pigmentosa"[All Fields]) OR "retinitis pigmentosa"[All Fields]`. Sem filtro de idioma ou de tipo. Inclui revisões, capítulos, relatos, cartas, correções, modelos animais e menções periféricas. A janela de entrada difere da data da edição da revista. Quinze itens indicam ano editorial posterior a 2026, mas já estavam disponíveis na coleta.

[ESearch e EFetch do NCBI](https://www.ncbi.nlm.nih.gov/books/NBK25501/) forneceram os metadados. Foram conferidos os conjuntos de PMIDs de cada lote. O XML temporário foi usado para extrair identificadores, referências e indicadores, sem reproduzir resumos ou textos completos na entrega. O índice preserva nove entradas marcadas como retiradas por `Retracted Publication` ou `RetractionIn`. Elas foram excluídas da contagem de títulos por gene e da síntese selecionada. Outras correções ou alertas podem não ter sido detectados. [Termos da NLM](https://www.ncbi.nlm.nih.gov/home/about/policies/)

## Registros e números

A [API v2 do ClinicalTrials.gov](https://clinicaltrials.gov/data-api/api) foi consultada com `query.cond=Retinitis Pigmentosa`, sem restrição de fase, status, desenho ou país. A versão foi 2.0.5, com dados de 22/12/2026 às 10:00:05, segundo o provedor. O total informado era igual à página completa de 330 estudos. Os campos selecionados estão em [coletar.py](../scripts/coletar.py). Para os 41 com `hasResults=true`, foram recuperados os resultados por NCT e conferidas as datas de atualização. A situação global não determina acesso por centro nem eficácia.

- **Estudos.** A identificação é o NCT. `inscritos` pode representar uma estimativa ou a contagem efetiva, conforme `contagem`. A população de um desfecho pode ser menor. `resultados` reflete apenas a presença do módulo de resultados na plataforma. `primarios` reúne medidas e prazos conforme o protocolo na versão recuperada. Não houve auditoria de versões históricas ou de mudanças de desfecho.
- **Desfechos e grupos.** A chave é o NCT mais o número do desfecho na lista de resultados. Há linhas sem teste inferencial, e um mesmo desfecho pode ter várias análises, grupos, tempos e categorias. A tabela de grupos mantém unidade, denominador informado quando disponível, medida, dispersão e limites. O denominador mais específico disponível tem prioridade. Há medidas por grupo para 89 dos 91 primários. [Sirius](https://clinicaltrials.gov/study/NCT05158296?tab=results) e [Celeste](https://clinicaltrials.gov/study/NCT05176717?tab=results) foram encerrados antes de disponibilizar essas medições. A tabela de desfechos conserva os campos de população analisada quando preenchidos. Campos ausentes não valem zero. A ordem dos grupos não define sozinha o sentido de um contraste. Consulte a fonte antes de interpretar valores. Não foram extraídas todas as medidas secundárias ou tabelas de eventos adversos.
- **Vínculos.** Cada par NCT–PMID é único. `CT_BACKGROUND` indica contexto, `CT_RESULT` uma referência de resultado e `CT_DERIVED` um vínculo derivado pelo registro. `PUBMED_NCT` vem da expressão NCT seguida por oito dígitos no título, resumo ou identificador de banco de dados PubMed. A união é restrita aos NCTs coletados e contém 672 pares. A presença do NCT pode ser apenas menção. A ausência pode decorrer de indexação incompleta. Os links editoriais das fichas acrescentam contexto, mas não alteram as contagens automáticas.
- **Triagem.** Entre os 218 registros intervencionais, 96 constavam como concluídos e 36 como concluídos e randomizados. Foi feita uma classificação editorial destes 36 pelo título, condições e desfechos em retina, complicação ocular, psicossocial ou transporte e doença sistêmica. Casos mistos com objetivo retiniano foram mantidos. `analisar.py` enumera as oito exceções. Uma triagem por uma única leitura não substitui seleção em duplicata. Os ensaios em andamento, interrompidos e não randomizados foram mantidos no índice amplo.
- **Fichas.** Seleção narrativa intencional de 38 perguntas e comparações apoiada por 45 PMIDs distintos, 22 NCTs e fontes complementares indicadas nas linhas. Foram priorizados ensaios controlados, seguimento, estudos de história natural, mecanismos com plausibilidade, resultados negativos, risco e diferenças entre estudos iniciais e confirmatórios. Síntese baseada sobretudo em resumos, campos dos registros e documentos adicionais. Não houve extração dupla, classificação GRADE, avaliação formal de viés ou metanálise. As fichas não são unidades independentes. Quando vários identificadores aparecem na mesma linha eles contextualizam a pergunta em conjunto, sem pressupor que todo artigo reporte resultados de cada registro.

O [registro neerlandês de LUMEOS](https://onderzoekmetmensen.nl/en/node/52296/pdf) e a [avaliação do ICER de RESTORE](https://icer.org/wp-content/uploads/2026/06/ICER_Retinitis-Pigmentosa_Unmasked-Final-Report_061026.pdf) foram usados como fontes externas e distinguidos de artigos revisados por pares. A [carta da Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/sangue/terapias-avancadas/ensaios-clinicos-autorizados/cartas-de-aprovacao/carta-de-aprovacao-luxturna.pdf/@@download/file) e a [ficha da FDA](https://www.fda.gov/vaccines-blood-biologics/cellular-gene-therapy-products/luxturna) delimitam a indicação de Luxturna. Registro sanitário, cobertura, elegibilidade e disponibilidade local são questões separadas.

## Genes e funções

[Orphadata, produto 6 em inglês](https://www.orphadata.com/data/xml/en_product6.xml) de 14/12/2026, versão 1.15. A seleção por nome inclui “retinitis pigmentosa”, “Usher syndrome” ou o nome exato “Bardet-Biedl syndrome”. Foram extraídas 151 associações, com 140 símbolos distintos. O núcleo [ORPHA 791](https://www.orpha.net/en/disease/detail/791) tem 89 relações descritas como causais germinativas, sete com perda de função especificada e duas candidatas (CA4 e IDH3A). A classificação foi conservada. O [artigo sobre IDH3A](https://pubmed.ncbi.nlm.nih.gov/28412069/) apresenta evidência de causalidade em famílias, ilustrando a necessidade de confrontar a base com as fontes primárias. Não se trata de curadoria independente do nível de validade de cada gene. O PMID 28442540, citado para AHI1, não foi recuperado no EFetch e não foi substituído. Para RPGR e RP2 o campo de validação do XML está vazio.

O código SwissProt da Orphanet foi ligado ao [UniProtKB](https://rest.uniprot.org/) para obter os termos da [Gene Ontology](https://geneontology.org/) relativos a processo, componente e função. Há 131 proteínas, 93 no núcleo de RP. Os cinco ausentes no núcleo são genes de pequenos RNAs. Os termos podem ser incompletos, inferidos ou compartilhados por outros tecidos. O agrupamento nos 13 módulos é editorial. As leituras de cada módulo explicam a via ou o contexto clínico e não pretendem validar individualmente todos os genes.

A contagem por símbolo exige correspondência exata, sensível a maiúsculas, sem letras ou números adjacentes, no título principal de cada registro da primeira busca. Um artigo pode mencionar vários genes. Homônimos, grafias, nomes antigos e ausência do símbolo no título introduzem erro. Não use esta frequência para estimar prevalência, importância, eficácia ou grau de certeza.

Dados adaptados de Orphanet © 2026, [Orphadata](https://www.orphadata.com/), e do [UniProt Consortium](https://www.uniprot.org/help/license), sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Os dados da [Gene Ontology](https://geneontology.org/docs/go-citation-policy/) têm atribuição ao Gene Ontology Consortium. Preservar a atribuição original. [Condições do ClinicalTrials.gov](https://clinicaltrials.gov/about-site/terms-conditions). As classificações locais e interpretações não são endossadas pelas bases de origem.

## Reproduzir e atualizar

Os CSVs usam UTF-8 com BOM, vírgula e aspas quando necessário. Há listas internas separadas por barra vertical ou espaços nas colunas de identificadores das fichas. Importar PMIDs e NCTs como texto. Alguns campos textuais com início interpretável como fórmula recebem apóstrofo. Para valores p, o sinal inicial de igualdade é omitido. Fonte de cada registro nas colunas de URL.

No diretório do projeto, com Python 3.10 ou posterior e biblioteca padrão, conferir a cópia entregue e refazer os produtos derivados sem rede.

```sh
python3 scripts/verificar.py
python3 scripts/analisar.py
python3 scripts/painel.py
python3 scripts/verificar.py
```

Para uma **nova edição**, use uma cópia em pasta separada com diretório irmão `fontes` vazio. A coleta aproveita arquivos de cache presentes nessa pasta. Não misture datas. O programa usa os serviços públicos, respeita espaçamento entre chamadas e pode interromper se a consulta ultrapassar uma página ou o PubMed deixar de recuperar algum PMID. Divida as janelas ou investigue os avisos antes de prosseguir.

```sh
python3 scripts/coletar.py
python3 scripts/ligar.py
python3 scripts/indexar.py
python3 scripts/desfechos.py
python3 scripts/analisar.py
python3 scripts/painel.py
```

A atualização automática abrange as tabelas coletadas e os cruzamentos. Atualize manualmente as decisões de triagem, fichas, agrupamentos, data e totais do painel, status citados, relatório e testes para outra edição. Aplique novas verificações de retratação e das referências antes de interpretar dados revisados. Para recriar o PDF, imprima `docs/resumo.html` em A4, escala de 100%, sem margens adicionais, com fundos e sem cabeçalho do navegador.

**O que falta para ampliar a cobertura.** Uma revisão sistemática completa exigiria consultas específicas de cada gene e sinônimo, bases adicionais como Embase e LILACS, outros registros internacionais, leitura integral com acesso legítimo, revisão em duplicata, avaliação de viés e rastreamento contínuo de correções. Não foram coletados genomas individuais, imagens de retina, prontuários ou dados brutos de ensaios.
