# O que as retinas e os organoides dizem sobre as hipóteses?

**O sinal conjunto de CLRN1 e STAT3 não se generalizou.** Ele merece ser investigado como possível resposta de alguns modelos de RP. O resultado mais importante do teste externo foi delimitar essa ideia. Usamos exclusivamente matrizes de expressão públicas. As análises são descritivas, sem estimativa de eficácia terapêutica.

## 1. Onde os genes aparecem em retina humana saudável?

Somamos as contagens por classe celular em cada doador antes de calcular a mediana entre doadores. Assim, cada doador qualificado pesa uma vez. Em [GSE137537](https://pubmed.ncbi.nlm.nih.gov/31653841/) há 20.091 células e três doadores. Em [GSE148077](https://pubmed.ncbi.nlm.nih.gov/32555229/) há 84.982 e sete, respectivamente. As **105.073 células** correspondem à entrada da análise. Os filtros reduzem o total utilizável em cada classe. Os números abaixo são medianas de contagens por milhão (CPM). As colunas A e B correspondem aos estudos na ordem citada.

| Gene | Bastonetes A | Cones A | Bastonetes B | Cones B | Interpretação |
|---|---:|---:|---:|---:|---|
| TXNIP | 4,32 | 63,05 | 5,34 | 12,90 | Valor maior em cones nos dois estudos. Baixa fração de células com sinal. |
| NXNL1 | 209,37 | 105,08 | 57,48 | 120,58 | A ordem das classes se inverte. Não separar RdCVF de RdCVFL por RNA total. |
| SARM1 | 29,31 | 63,05 | 8,72 | 11,09 | Em cones, 3 de 3 e 4 de 6 doadores com sinal. Atividade da enzima continua desconhecida. |

Os atlas cobrem 174 e 179 dos 184 genes. Em 174 genes comuns, a correlação de postos de Spearman entre atlas foi 0,899 para bastonetes, 0,815 para cones, 0,829 para bipolares e 0,404 para ganglionares. Removendo genes com ambas as medianas zero, os valores de bastonetes e cones passaram para 0,890 e 0,733. Na periferia, bastonetes mantiveram 0,860 e ganglionares caíram para 0,218. Faltou um segundo doador qualificado de cones periféricos no estudo B. Não somar a periferia ao conjunto.

Em GSE148077, a mediana de **CLRN1** em glia de Müller foi 204,16 CPM, com detecção em sete de sete doadores. Em GSE137537 a categoria mais ampla de macroglia teve 271,19 CPM. Não equiparamos as duas classes. A classe epitélio pigmentar está ausente destes atlas. Sinais de RNA ambiente, eficiência de captura e dissecção regional limitam comparações. Presença de RNA não prova localização ou atividade da proteína.

[Grupos e exclusões](grupos.csv) · [Estimativas e quartis](expressao.csv) · [Concordância completa](concordancia.csv) · [Matrizes e identificadores](matrizes.csv)

## 2. Quais mudanças se repetem em organoides humanos?

Cruzamos os 183 genes mapeados em dois estudos. Em [RP2](https://pubmed.ncbi.nlm.nih.gov/32531192/) comparamos os grupos KO e R120X com o controle de dia 150. Em [PRPF31](https://pubmed.ncbi.nlm.nih.gov/35974011/) comparamos o grupo sintomático Cys247X com a referência isogênica aos dias 100 e 130. Cada contraste compara réplicas de culturas. Estágios de maturação, linhagens e causas são diferentes. Há grupos que compartilham controles. Quatro comparações não representam quatro coortes independentes.

A triagem reteve genes com pelo menos 1 CPM em ambas as medianas, direção comum e sinal preservado ao omitir uma réplica de cada vez. Os valores são log₂ da razão entre medianas após somar 1 CPM a cada uma. Valores positivos indicam maior abundância no grupo afetado.

| Gene | RP2 KO | RP2 R120X | PRPF31 D100 | PRPF31 D130 | Manteve com os outros controles? |
|---|---:|---:|---:|---:|---|
| AGBL5 | +0,07 | +0,11 | +0,06 | +0,06 | Não |
| CLRN1 | +0,53 | +0,61 | +0,44 | +0,33 | Sim |
| CLU | +0,52 | +0,52 | +0,37 | +0,39 | Não |
| HIF1A | −0,42 | −0,36 | −0,29 | −0,21 | Não |
| HKDC1 | +0,63 | +0,45 | +0,48 | +0,94 | Não |
| STAT3 | +0,50 | +0,61 | +0,35 | +0,20 | Sim |

Com os dois comparadores adicionais de PRPF31, assintomático e controle em cada tempo, sobraram **CLRN1 e STAT3** em oito contrastes. Com piso de 5 CPM, restou apenas **STAT3**. O piso maior exclui CLRN1 pela baixa expressão no modelo RP2. Os filtros foram escolhidos na exploração. Não são testes de significância e não eliminam falsos positivos.

**Explicação rival.** O aumento de CLRN1 pode refletir mais glia na cultura. Calculamos por amostra log₂[(CLRN1 + 1)/(marcador + 1)] e comparamos medianas. A diferença ficou positiva em sete de oito contrastes com GLUL e cinco de oito com RLBP1. Com RLBP1, os dois contrastes isogênicos de PRPF31 inverteram o sinal. Ambos os marcadores podem variar com maturação ou doença. Esse teste não desconta precisamente a proporção celular.

[Resultados por gene e contraste](modelos.csv) · [Triagem sem ocultar falhas](../cruzamentos/triagem.csv) · [Teste dos marcadores](sensibilidade_clrn1.csv) · [Proveniência GEO](geo.csv)

## 3. A previsão se sustenta em RDH12?

Consultamos os dados públicos de [RP dominante](https://pubmed.ncbi.nlm.nih.gov/40365019/) e [amaurose congênita de Leber recessiva](https://pubmed.ncbi.nlm.nih.gov/42884126/) depois da triagem. Encontramos as mesmas 20 colunas e valores idênticos em 21.862 linhas compartilhadas entre GSE271751 e GSE283720. Contamos uma vez as oito amostras de referência e as doze dominantes. A segunda série acrescenta quatro recessivas. A tabela usa diferenças de medianas na escala estabilizada de variância (VST) fornecida pelos autores. Não somar essas magnitudes às razões em CPM.

| Gene | Dominante vs referência | Subgrupo A1 | Subgrupo A2 | Recessiva vs referência |
|---|---:|---:|---:|---:|
| CLRN1 | −0,650 | −0,814 | −0,508 | −0,585 |
| STAT3 | +0,041 | +0,105 | −0,047 | −0,197 |

A redução de CLRN1 contraria a previsão de aumento universal. O pequeno contraste agregado de STAT3 encobre sinais opostos nos subgrupos definidos pelos cabeçalhos. Essa divergência pode resultar de maturação, composição ou fundo genético. Não autoriza atribuir causalidade a RDH12. [Tabela dos 175 genes](rdh12.csv) · [Fontes e assinaturas dos arquivos](rdh12_fontes.csv)

## 4. Uma pista farmacológica que exige cautela

O [preprint sobre halofantrina](https://pubmed.ncbi.nlm.nih.gov/42183349/) disponibiliza GSE327431. Na mesma linhagem afetada por variantes em CEP290, cinco réplicas com a substância e cinco com veículo mostraram razões log₂ de +0,80 em BSG, +0,63 em SLC2A1 e −0,27 em NXNL1. Esses genes foram inspecionados por seu papel na pergunta H01. A direção mista e a falta de outras linhagens impedem inferir resgate metabólico. Não medimos transporte de glicose, proteína ou melhora visual. Não houve confirmação independente de segurança ou eficácia clínica.

## 5. Decisão para pesquisa

A [pergunta H02](../hipoteses/README.md#h02) passa a ser específica de RP2 e PRPF31. A prioridade é verificar a direção dentro do mesmo tipo celular em dados de outras linhagens, controlando maturação e perda de bastonetes. A interpretação enfraquece se o sinal desaparecer dentro dessas classes. Estudos de [Usher 3A](https://pubmed.ncbi.nlm.nih.gov/42545893/) e [sinalização de STAT3 em bastonetes](https://pubmed.ncbi.nlm.nih.gov/41992230/) apoiam a relevância dos compartimentos. Nenhum demonstra uma ligação causal CLRN1–STAT3 nesses dois genótipos.
