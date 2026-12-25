# Estados gliais e replicação transcriptômica

Em organoides RPGR, **a direção de CLRN1 se inverte entre D150 e D200 nos grupos classificados como glia de Müller**. A concordância entre os dois métodos sobre quais células pertencem a esses grupos é baixa. Nos camundongos de Lee, **as assinaturas de ciclo e de progenitor se dissociam** entre a manipulação de Prox1 na linhagem glial e a deleção condicional em células bipolares. Os dados sustentam a investigação do estado celular como modificador. A necessidade de um estado permissivo específico para regeneração funcional continua em aberto.

[Protocolo anterior aos contrastes](PROTOCOLOS/GLIA_RNA.md) · [Fontes e direitos](../../manifests/fase5/glia_fontes.csv) · [Entradas numéricas](../../manifests/fase5/glia_entradas.csv) · [Resultados](../../resultados/fase5/glia/)

## 5F · O que o objeto RPGR acrescentou

O depósito de Li tem dois scripts, o dicionário e um único objeto Seurat, sem matriz anotada menor na versão 5. A publicação remete ao SRA e ao Figshare. O relatório de análises ENA não trouxe uma segunda matriz. Um piloto HTTP de 1 MiB confirmou gzip e a estrutura esparsa. Obtivemos o RDS de 1.480.039.867 bytes do Figshare público. Conferimos o MD5 do depósito, bd634e5a4efaf4d9b3627face45f93ce, e registramos SHA-256. Um piloto em 1.000 células RPGR-D40 precedeu a extração completa. Para este leitor de gzip, mesmo o piloto numérico precisa percorrer os blocos até os metadados. A transferência do arquivo completo ocorreu depois do teste de prefixo. Dados sob CC BY 4.0 segundo DataCite v5, campo de licença nulo no retorno Figshare. O texto do artigo tem licença própria CC BY-NC-ND 4.0. [Li et al., PMID 39592612](https://pubmed.ncbi.nlm.nih.gov/39592612/) · [Depósito v5](https://doi.org/10.6084/m9.figshare.26240633.v5)

Lemos as contagens RNA esparsas originais, 31.815 genes × 65.101 células, 226.382.241 entradas positivas. Ordem e unicidade de barcodes, grupos, dias, anotação, remoção de dupletos, UMI e genes por célula foram conferidos com o dicionário e os metadados. As somas por grupo reproduzem a Tabela 2. O artigo destaca 71.096 células antes dos filtros. Restaram 34.265 RPGR e 30.836 controle. Há oito bibliotecas, **uma por condição e dia**, de apenas duas linhagens não isogênicas. Não é possível separar doença, doador e linhagem nestes contrastes. A presença de dois a três organoides por tempo não restitui réplicas após o agrupamento. [Unidades e acessos ENA](../../manifests/fase5/glia_rpgr_unidades.csv) · [Piloto](../../resultados/fase5/glia/rpgr_piloto.csv)

O rótulo original é `ano`. O código de agrupamento disponibilizado pelos autores usa Harmony com o grupo patológico `Ct`. Isso pode alterar a anotação quando grupo e linhagem coincidem. A análise utiliza as contagens sem transformação Harmony. O segundo método reproduz o [painel da Fase 4](../fase4/PROTOCOLOS/RNA.md), sem usar CLRN1 ou STAT3 na classificação. Nas duas análises, somamos por biblioteca e classe, com toda a biblioteca daquela classe no denominador. A razão é log₂[(CPM afetada + 1)/(CPM controle + 1)]. Exigimos ≥20 células e ≥1 CPM em ambas as bibliotecas. O sinal de um logaritmo perto de zero é particularmente frágil.

| Dia RPGR | Müller pelo rótulo publicado, afetada / controle | CLRN1 publicado | CLRN1 painel | STAT3 publicado | STAT3 painel |
|---|---:|---:|---:|---:|---:|
| 40 | 39 / 55 | +2,623 | −0,094 | −0,794 | −0,373 |
| 90 | 96 / 20 | Abaixo do piso | −0,851 | +0,554 | +0,382 |
| 150 | 23 / 121 | +1,396 | +0,698 | −1,769 | −0,495 |
| 200 | 1.633 / 158 | −3,045 | −1,639 | +0,048 | +0,053 |

![RNA de CLRN1 por estágio e componentes do contraste global de STAT3](../../resultados/fase5/glia/rpgr.png)

**Diagnóstico exploratório posterior aos contrastes.** Comparamos os próprios rótulos célula a célula por interseção sobre união. Em D150 apenas 6/387 células chamadas Müller por algum dos métodos na cultura RPGR e 14/704 no controle receberam os dois rótulos. Em D200 foram 397/2.140 e 29/780. Além disso, o grupo RPGR publicado de D150 contém só 10 UMI de CLRN1 em sete células. A estabilidade de direção nos dois últimos dias coexiste com grande incerteza na identidade celular. Os dois métodos usam as mesmas células. A comparação não constitui replicação independente. [Sobreposição por classe](../../resultados/fase5/glia/rpgr_sobreposicao_exploratoria.csv) · [Contagens, frações celulares e de UMI](../../resultados/fase5/glia/organoides_pseudobulk.csv)

### A mudança no conjunto pode esconder sinais opostos

Escrevendo o CPM total como soma do CPM de cada classe multiplicado pela fração de UMI dessa classe, a diferença afetada menos controle se decompõe exatamente em duas parcelas para classes compartilhadas com ≥20 células. A primeira multiplica o CPM médio entre os grupos pela variação da fração de UMI. A segunda multiplica a fração média de UMI pela variação do CPM intraclasse. Os grupos pequenos ou ausentes em um lado e as células não classificadas entram em dois resíduos próprios. Todos os genes contribuem no denominador e as classes com expressão baixa entram na identidade contábil. O piso de expressão regula a interpretação do contraste individual. Frações de UMI dependem também do conteúdo e da captura de RNA.

| Contraste do pool | Composição, CPM | Intraclasse, CPM | Sem classe ou cobertura, CPM | Total, CPM |
|---|---:|---:|---:|---:|
| RPGR D200, STAT3, rótulos publicados | +10,544 | −6,701 | −0,049 | +3,794 |
| RPGR D200, CLRN1, rótulos publicados | −0,907 | −6,139 | 0,000 | −7,046 |
| PRPF31 D285, CLRN1, painel principal | −0,136 | +0,235 | +1,514 | +1,613 |

O aumento global de STAT3 em D200 é compatível com queda média ponderada dentro das classes elegíveis. Em PRPF31 o sinal global de CLRN1 depende sobretudo do resíduo. As parcelas descrevem as misturas observadas e não identificam causas. [Balanços de todos os genes](../../resultados/fase5/glia/organoides_composicao.csv)

**Comparação de contexto.** Nos grupos Müller de RPGR, LDHA cai de +1,211 em D150 para −2,356 em D200 pelo rótulo publicado e de +3,84 para −0,90 pelo painel. Em PRPF31 D285, LDHA e CLRN1 têm contrastes negativos no painel, −1,15 e −0,329. Outros sinais divergem. RLBP1 em D200 RPGR é negativo e em D285 PRPF31 positivo. TXNIP em D200 RPGR muda de sinal conforme a anotação. GFAP no controle D200 publicado fica abaixo de 1 CPM. Os marcadores GNAT1, PDE6B e SAG dos bastonetes RPGR têm contrastes positivos em D150 e D200. Em PRPF31 D285, PDE6B e SAG têm contrastes negativos. GLUL, RLBP1 e GNAT1 participam da classificação do painel. O RNA desses genes não identifica por si só metabolismo, atividade de STAT3, função glial, perda de fotorreceptores ou degeneração. Maturação desigual é uma explicação concorrente. [Contrastes e elegibilidade](../../resultados/fase5/glia/organoides_contrastes.csv)

Reutilizamos as quatro matrizes PRPF31, verificando exatamente células, contagens e biblioteca de 533 registros comuns da Fase 4. Um pool por linhagem e tempo impede generalização. Mantivemos as 20 colunas RDH12 iguais em 21.862 genes uma única vez, com as quatro colunas AR extras. O sinal de CLRN1 é negativo nos contrastes RDH12, com divergência de STAT3 entre A1 e A2. AD e seus recortes A1/A2 se sobrepõem. O bulk RDH12 em VST não identifica a classe responsável. D200 e D285 são estágios finais relativos destas culturas. A uniformidade de CLRN1/STAT3 foi contrariada no conjunto descritivo. [Mapa de contrastes elegíveis](../../resultados/fase5/glia/alvos_entre_estudos.csv) · [Bellapianta et al.](https://pubmed.ncbi.nlm.nih.gov/41595581/) · [Duplicação RDH12](../../resultados/fase4/rna/rdh12_duplicatas.csv)

A busca dirigida no PubMed por `(RPGR OR PRPF31 OR RDH12) AND retinal organoids AND (isogenic OR "single-cell" OR "single cell")` retornou sete registros. Wang reutiliza SRP535874, apesar de apresentar também uma família clínica. Sladen estuda RPGR isogênico com desfecho de localização de opsina. Georgiou avalia PRPF31, com controle isogênico e proteômica, incluindo alterações em vias lisossomais e autofágicas. Essas fontes não oferecem uma segunda comparação equivalente de CLRN1 e STAT3 nos quatro tempos e classes. A ligação da via lisossomal com IDUA é uma hipótese entre mecanismos. [Wang](https://pubmed.ncbi.nlm.nih.gov/42306097/) · [Sladen](https://pubmed.ncbi.nlm.nih.gov/38339118/) · [Georgiou](https://pubmed.ncbi.nlm.nih.gov/35297555/)

## 5E · Prox1, lesão e estados celulares

No [estudo de Lee et al.](https://pubmed.ncbi.nlm.nih.gov/40133314/), a proteína pode chegar à glia de Müller por transferência intercelular. Quantificar o transcrito Prox1 na glia não mede essa transferência. Recuperamos texto integral, suplemento, [planilha das figuras](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937340.1/41467_2025_58290_MOESM4_ESM.xlsx), cinco matrizes SMART de linhagem glial e quatro matrizes 10x de retina inteira. Esses dois experimentos do mesmo artigo usam intervenções e populações distintas. Os acessos KAP240958 e KAP240959 são depósitos do estudo, sem contagem adicional. A exposição aguda de camundongos à lesão por MNU é distinta da degeneração genética em rd10 e Rp1.

Em cada desenho, calculamos a diferença entre grupos quatro dias após lesão menos a diferença correspondente sem lesão. São contrastes transversais entre bibliotecas. Em [GSE290470](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290470), comparamos bloqueio por anticorpo e controle sobre células da linhagem Glast marcadas e isoladas. Demos peso igual aos dois arquivos controle d4. Em [GSE290239](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290239), comparamos deleção condicional de Prox1 e controle na glia putativa da retina inteira. Os marcadores e os dois critérios de qualidade estão no [protocolo](PROTOCOLOS/GLIA_RNA.md).

| Seleção | Ciclo principal / estrito, pp | Progenitor principal / estrito, pp | Interseção dos dois, principal / estrito, pp |
|---|---:|---:|---:|
| SMART, linhagem glial | −0,354 / −1,379 | +4,037 / +6,942 | 0 / 0 |
| 10x, glia putativa | +3,321 / +6,248 | −4,323 / −0,846 | +0,279 / +0,815 |
| 10x, retina inteira | +1,667 / +4,240 | −1,331 / +1,033 | +0,137 / +0,411 |

![Contrastes nos painéis de ciclo e progenitor nos dois desenhos](../../resultados/fase5/glia/prox1.png)

**Resultado negativo do teste primário.** Na linhagem SMART, o contraste de ciclo ficou abaixo de zero com cada controle d4 separadamente (−0,267 e −0,442 pp). Apenas 4/5.187 colunas expressavam simultaneamente dois marcadores do painel de ciclo. As medianas de genes detectados variam de 91 a 317. O filtro estrito conserva 41/1.058 no controle d0 e 654/1.907 no anti-Prox1 d4. No último grupo, 97 de 99 colunas positivas para progenitor também são positivas para suporte. A expressão pode refletir profundidade, estado glial misto e perda seletiva de células. O baixo poder de detecção restringe a refutação ao painel de RNA. A incorporação de EdU entre dias e a expressão de RNA no dia amostrado têm janelas diferentes. [Cobertura](../../resultados/fase5/glia/prox1_qc.csv) · [Perfis e numeradores](../../resultados/fase5/glia/prox1_perfis.csv)

**Comparação secundária.** Em 10x, 451/4.984 células de glia putativa na deleção e 224/3.933 no controle d4 satisfazem a regra de ciclo. Delas, respectivamente 57 e 34 também satisfazem a regra de progenitor. Os marcadores de suporte definem a própria seleção de glia 10x. É possível perder os estados que já desligaram esses genes. Os contrastes principais de NFI e Notch têm direções opostas nos dois métodos. O painel Hippo é positivo nos dois (+1,156 pp em SMART e +2,238 pp na glia putativa 10x). Sem vínculo entre animais e células, o tamanho da amostra independente para inferência não é identificável. A direção a partir de pseudotempo também seria sensível à escolha da raiz, fixada pelos autores em uma célula distante do grupo exposto. Os dados resolvem apenas coexpressão e composição. [Contrastes completos](../../resultados/fase5/glia/prox1_interacoes.csv)

### O que liga uma célula reativa à função visual?

| Etapa | Evidência direta e limite |
|---|---|
| Quiescência e reatividade | Hoang encontrou redes diferentes entre peixe-zebra, ave e camundongo e investigou NFI em camundongo. Em peixe-zebra, Sahu implicou Notch no limiar de resposta à lesão. Detecção de Nfia/Nfib/Nfix ou Notch1/Hes1/Hes5 não mede atividade. [Hoang](https://pubmed.ncbi.nlm.nih.gov/33004674/) · [Sahu](https://pubmed.ncbi.nlm.nih.gov/34415582/) |
| Entrada em ciclo e destino | Em peixe-zebra, Yap participa da resposta e geração de fotorreceptores. Em mamíferos adultos, Laserna observou geração predominante de glia após ativação transitória de YAP e apenas uma fração de células semelhantes a bipolares. Xie separou fases proliferativa e neurogênica. O painel Hippo inclui Wwtr1, que codifica TAZ. A abundância dos transcritos não resolve localização nuclear ou atividade da via. [Lourenço](https://pubmed.ncbi.nlm.nih.gov/34616723/) · [Laserna](https://pubmed.ncbi.nlm.nih.gov/42318179/) · [Xie](https://pubmed.ncbi.nlm.nih.gov/42604557/) |
| Identidade e maturação | Wohlschlegel observou neurogênese associada a ASCL1 em glia de retina humana fetal e de organoides in vitro. Em animais, a entrada sináptica em neurônios derivados da glia descrita por Jorstad sustenta integração parcial. O tecido humano adulto em Lee é de um doador com RP e um controle. Não há ensaio de regeneração funcional em pessoas. [Wohlschlegel](https://pubmed.ncbi.nlm.nih.gov/38039971/) · [Jorstad](https://pubmed.ncbi.nlm.nih.gov/28746305/) |
| Persistência e suporte | Os suplementos 17–23 de Lee mostram limites no estágio tardio, perda de expressão do anticorpo e evidência de preservação de cones. Recuperação de acuidade pode envolver fotorreceptores existentes. GLUL/RLBP1 em RNA são insuficientes para verificar manutenção de captação de glutamato, suporte metabólico e função de barreira. [Suplemento de Lee](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937340.1/41467_2025_58290_MOESM1_ESM.pdf) |

**Duração e incerteza da unidade experimental.** Recalculamos os limiares médios de acuidade optomotora na escala da planilha. Em rd10 (Fig. 7i), a diferença média anti menos controle foi +0,0068 em P25, +0,1223 em P35, +0,0398 em P45 e +0,0017 em P60. A legenda relata n=8 e cinco ninhadas, mas os campos numéricos da planilha variam de 4 a 26 por braço e idade. Em Rp1 (Fig. 8g/h), os autores citam três ninhadas. Na série iniciada aos seis meses, o contraste em 7 meses foi +0,0743 e em 13 meses −0,0138, este último com seis linhas controle e duas anti. Aos 13,5 e 14 meses falta o braço anti nessa série. A série iniciada aos dois meses ainda apresenta diferença positiva aos 14 meses (+0,0598) com as duas médias baixas. A discrepância de linhas e amostra impossibilita inferir a duração exata e a incerteza por animal. Não agrupamos tempos nem tratamos medidas repetidas como animais. As médias conferem com os valores armazenados nas fórmulas. [Todas as linhas agregadas por idade](../../resultados/fase5/glia/prox1_acuidade.csv)

A hipótese de estado permissivo prevê destinos funcionais diferentes mesmo entre populações que reentram no ciclo. O teste decisivo requer linhagens rastreadas, uma unidade animal recuperável, estado basal medido independentemente e separação de sobrevivência, maturação, saída sináptica, suporte remanescente e tarefa visual. Os resultados atuais deixam abertas explicações por neuroproteção, composição recuperada, técnica e estágio.

## Reprodução

Python 3.12, [dependências da Fase 4](../../scripts/fase4/requirements.txt). Na raiz, em shell POSIX, definir `GLIA_CACHE` como diretório externo para os dados Lee/Li e `RNA_CACHE` para os quatro pools PRPF31. Os padrões são `../scratch/fase5/glia` e `../scratch/rna`. O leitor XDR está limitado ao RDS específico conferido contra o manifesto. O piloto computacional mede consistência de contagens e metadados, sem estimar efeito biológico. Metadados e leituras bibliográficas foram curados separadamente. Novos downloads numéricos somaram cerca de 1,70 GB, sem FASTQ ou serviço pago. A reexecução a partir de cache vazio também consulta o GEO para PRPF31 (~131 MB). O leitor processa um intervalo de genes e células por vez e conserva os arquivos de células fora do Git. Matrizes de origem não constam no repositório.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/fase5/glia_obter.py lee
python scripts/fase5/glia_obter.py rpgr
python scripts/fase5/glia_organoides.py --piloto
python scripts/fase5/glia_organoides.py
python scripts/fase5/glia_prox1.py
python scripts/fase5/glia_figuras.py
python -m unittest discover -s tests/fase5 -p 'test_glia*.py' -v
```

Sem réplicas independentes recuperáveis, não há intervalos de confiança por doador ou animal nem testes de expressão diferencial por célula. Os filtros, as duas anotações e os controles separados delimitam sensibilidade descritiva. A busca de estudos complementares foi dirigida. Consultamos diretamente o artigo de Lee e os dados numéricos. Para os estudos complementares de NFI, Notch, YAP e ASCL1, a extração nesta fase usou os resumos primários no PubMed. O diagnóstico de sobreposição de rótulos foi acrescentado após os contrastes para investigar sua interpretação.
