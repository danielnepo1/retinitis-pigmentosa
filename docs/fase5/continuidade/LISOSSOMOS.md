# IDUA no epitélio pigmentar da retina

**Detectamos RNA nuclear de IDUA no EPR saudável, com detecção nas duas regiões em 2 de 4 doadores.** O resultado ficou abaixo do critério prévio para detecção reprodutível em ambas as regiões. O contraste submacular–periferia temporal mudou de direção na análise de sensibilidade e permanece indeterminado. A evidência canina de MPS I acrescenta envolvimento da retina interna, com a participação causal do EPR ainda em aberto. [Protocolo](PROTOCOLOS/LISOSSOMOS.md) · [Resumo numérico](../../../resultados/fase5_ext/liso/resumo.csv)

## RNA nuclear em EPR humano saudável

Reanalisamos as oito matrizes de RNA de Mullin e colaboradores, em quatro doadores com coleta de EPR submacular e temporal periférico. A fonte separou retina neural, EPR e coroide pela dissecação, e reteve núcleos que passaram pelos filtros conjuntos de RNA e ATAC. Conferimos os rótulos de biblioteca e região em cada matriz e os 1.707 núcleos da figura 1D, dos quais 609 submaculares e 1.098 periféricos. Cada matriz tem 36.601 colunas de genes com símbolos únicos. Excluímos as quatro colunas de metadados dos denominadores. Usamos contagens inteiras de RNA e as bibliotecas completas por doador e região. [GSE220155](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220155) · [Mullin, métodos e figura 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616710/)

| Gene | CPM mediana submacular | CPM mediana periférica | Pares com detecção nas duas regiões | Pares com maior CPM submacular / periférico / empate | Mediana pareada log₂ |
|---|---:|---:|---:|---:|---:|
| IDUA | 19,50 | 42,18 | 2/4 | 2 / 2 / 0 | −2,585 |
| CLN3 | 26,80 | 18,01 | 3/4 | 1 / 2 / 1 | −0,071 |
| PPT1 | 7,49 | 15,88 | 3/4 | 1 / 2 / 1 | −0,418 |
| GUSB | 14,32 | 18,18 | 2/4 | 1 / 3 / 0 | −0,568 |
| HEXA | 34,12 | 52,46 | 3/4 | 1 / 2 / 1 | −0,302 |
| TPP1 | 36,80 | 36,93 | 3/4 | 2 / 1 / 1 | +0,080 |

O recorte principal usa ≥20 núcleos em cada região de cada doador. O contraste é a mediana das razões log₂[(CPM submacular + 1)/(CPM periférico + 1)] de cada par. Os CPM da tabela são medianas de cada região. Entre os quatro doadores, a fração mediana de núcleos com IDUA detectável foi 0,94% na mácula e 2,86% na periferia. Ao exigir ≥50 núcleos por região, ficaram três pares, dos quais dois com detecção nas duas regiões, e a mediana passou a +0,824 log₂. Reduzir a pseudocontagem para 0,1 CPM com os quatro pares ampliou a magnitude para −4,223 log₂. A divisão 2/2 no recorte principal, a concentração de zeros e a mudança de sinal na análise de sensibilidade enfraquecem a hipótese de um viés regional consistente de IDUA. CLN3, PPT1, HEXA e TPP1 tiveram mais pares com detecção nas duas regiões do que IDUA e GUSB nesta captura. Esses dados medem representação de RNA nuclear sob as condições do estudo. [Contrastes](../../../resultados/fase5_ext/liso/contrastes.csv) · [Agregados regionais](../../../resultados/fase5_ext/liso/regioes.csv)

RPE65, BEST1 e RLBP1 tiveram detecção nas duas regiões em 4/4 pares. Os quatro controles de RNA mantiveram a direção regional publicada, com WFDC1 e SULF1 mais altos na mácula e ELN e SLC4A5 mais altos na periferia pelas medianas pareadas. ALDH1A3 teve mediana de RNA periférica maior neste recorte, com detecção nas duas regiões em 2/4. O resultado regional publicado para esse gene é de acessibilidade da cromatina. RHO apresentou frações medianas de detecção de 4,29% e 8,60% na mácula e periferia. Com o corte de 50 núcleos, as medianas passaram a 0,47% e 0,22%. RNA residual da retina neural é uma explicação possível para a detecção de RHO. O contraste de IDUA é sensível à composição dos pares e à captura, mesmo com controles de identidade e região coerentes. [Controles](../../../resultados/fase5_ext/liso/contrastes.csv) · [Mullin, figuras 2 e 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616710/)

## O que os modelos mostram sobre o local da disfunção

Nenninger e colaboradores avaliaram um modelo canino sistêmico de MPS I, com um único alelo de perda grave de função em IDUA na colônia, em animais de 1,1 a 2,1 anos. Na histologia de 10 afetados e 8 controles, descreveram raras inclusões em células ganglionares coradas por luxol fast blue, indicador indireto de armazenamento de gangliosídeos. Na imuno-histoquímica de seis animais por grupo, a média da área retiniana marcada para LIMP2 foi 5,932% nos afetados e 3,098% nos controles, diferença de 2,834 pontos percentuais. A marcação se concentrou principalmente na camada ganglionar e plexiforme interna. A quantificação excluiu o EPR. Os autores não observaram lesão do EPR na histologia usada. A córnea e a dilatação pupilar limitaram a fundoscopia, e não houve eletroretinografia. A topografia sustenta envolvimento da retina interna neste modelo sistêmico, com sensibilidade e cronologia insuficientes para julgar uma contribuição do EPR em genótipos hipomórficos humanos. [Nenninger, métodos e figuras 5–6](https://pubmed.ncbi.nlm.nih.gov/36601751/)

Em **CLN3**, Han e colaboradores ligaram uma alteração do metabolismo de esfingolipídios no EPR à perda dos segmentos externos de fotorreceptores em um modelo humano de organoide–EPR. Observaram resultados moleculares e estruturais concordantes em miniporco e olhos doados, dentro da mesma linha de investigação. Em **PPT1**, camundongos deficientes apresentaram agregados SQSTM1/p62 na camada nuclear interna aos 45 dias, seguidos de perda multiclasse aos 240 dias. A morfometria incluiu seis animais por idade e genótipo. Os dois modelos mostram formas distintas de comprometimento retiniano lisossomal. Seus mecanismos e sua progressão foram medidos sob alterações de genes e substratos diferentes. [Han](https://pubmed.ncbi.nlm.nih.gov/42647598/) · [Atiskova, figuras 6–9](https://pmc.ncbi.nlm.nih.gov/articles/PMC6775149/)

Em **IDUA**, o contraste em tecido saudável indica onde o transcrito foi observado. A série clínica hipomórfica estabelece o contexto de deficiência residual e apresentação predominantemente retiniana em um grupo recrutado por RP. A patologia canina localiza marcadores de armazenamento em um modelo sistêmico. Distinguir contribuição do EPR e déficit nos fotorreceptores requer medir atividade de IDUA, armazenamento de glicosaminoglicanos e função de cada tecido em um mesmo modelo informativo. Perda de fotorreceptores anterior a um defeito de EPR adequadamente medido, ou persistente após correção específica e funcional do EPR, enfraqueceria seu papel dominante. Resgate conjunto do EPR e do fenótipo fotorreceptor com correção restrita ao EPR, acompanhada de medidas de captação da enzima pelas células vizinhas, acrescentaria evidência discriminante. [Lin](https://pubmed.ncbi.nlm.nih.gov/42838055/) · [Matriz de evidência](../../../resultados/fase5_ext/liso/funcional.csv)

## Reproduzir

Execute os comandos na raiz do repositório com o ambiente da Fase 5.

```sh
../rp5-env/bin/python scripts/fase5_ext/liso_epr.py --obter
../rp5-env/bin/python scripts/fase5_ext/liso_epr.py --cache ../scratch/liso
../rp5-env/bin/python -m unittest discover -s tests/fase5_ext -p 'test_liso*.py'
```

A execução usa o TAR público de 42.024.960 bytes e valida tamanho e SHA-256 contra o manifesto. A opção `--obter` baixa a versão fixada se ela estiver ausente. Com o TAR no cache, a execução é offline. A leitura levou cerca de 5 segundos, com pico de 28 MiB de memória e custo financeiro de R$ 0. Uma reexecução em outra pasta produziu CSV idênticos e um cálculo independente em NumPy conferiu o total de núcleos e os três contrastes de IDUA. Os totais regionais de núcleos aparecem somente no recorte principal, pois a diferença entre os totais dos dois recortes revelaria a contagem do par excluído. [Código](../../../scripts/fase5_ext/liso_epr.py) · [Proveniência e licenças](../../../manifests/fase5_ext/liso_fontes.csv)
