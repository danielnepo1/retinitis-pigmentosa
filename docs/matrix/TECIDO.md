# Tecido, cobertura e classificação celular

**F2 · contrastes agregados de RNA.** A direção de IDUA depende do mínimo de núcleos exigido. A direção de CLRN1 na glia putativa varia com o estágio de cultivo, a classificação e o organoide omitido. A Matrix mantém essas leituras separadas. As amostras de EPR, os organoides e os cortes de retina da [análise de energia](ENERGIA.md) não têm vínculo experimental entre si.

## IDUA regional

O [GSE220155](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220155) fornece EPR submacular e temporal periférico de quatro doadores adultos descritos como saudáveis. As oito matrizes de contagem nuclear somam 1.707 perfis. O [protocolo histórico](../fase5/continuidade/PROTOCOLOS/LISOSSOMOS.md) exige o mínimo de núcleos em ambas as regiões e pelo menos três pares. A análise usa contagens por milhão (CPM) de cada biblioteca. Primeiro calcula-se o log₂ da razão mácula/periferia de cada par, somando a pseudocontagem aos dois lados. Depois calcula-se a mediana dos logaritmos. As medianas regionais da tabela são descritivas e não entram na razão.

| Núcleos mínimos | Pseudocontagem | Pares | Detecção bilateral | Mediana mácula, CPM | Mediana periferia, CPM | Mediana log₂ pareada |
|---|---:|---:|---:|---:|---:|---:|
| 20 | 1 | 4 | 2 | 19,50 | 42,18 | −2,585 |
| 50 | 1 | 3 | 2 | 39,01 | 21,61 | +0,824 |
| 20 | 0,1 | 4 | 2 | 19,50 | 42,18 | −4,223 |

Como diagnóstico posterior, a Matrix removeu cada doador, com as duas regiões, uma vez. A 20 núcleos restaram três pares em cada repetição. **Duas omissões deram sinal positivo e duas negativo**, com ambas as pseudocontagens. A 50 núcleos a omissão foi suspensa porque restariam apenas dois pares. Nenhuma omissão representa nova amostra.

O resultado permite exibir regiões estáticas e cobertura. Não estima atividade enzimática, fluxo lisossomal, doença de um indivíduo ou mapa por célula. O depósito público não indica uma licença específica na série. Mantemos somente totais agregados, sem identificadores, valores individuais ou arquivos de contagem.

## CLRN1 e STAT3 nos organoides

O [módulo](../../retina_matrix/tissue.py) recalcula CPM a partir de somas de contagens e do total de RNA da classe em cada unidade. Exige pelo menos 20 células da classe, expressão de pelo menos 1 CPM nos dois lados e pseudocontagem de 1 CPM. Os numeradores se referem ao grupo afetado ou alterado e os denominadores ao controle do mesmo estudo e estágio.

**RPGR e PRPF31.** Há uma biblioteca agrupada por condição e estágio. A unidade disponível é o conjunto agrupado. Para RPGR comparam-se a anotação publicada e o painel de marcadores. Para PRPF31 comparam-se o painel e sua versão estrita. Dos 24 contrastes de CLRN1 e STAT3, 21 passaram pelos pisos. Os demais aparecem como ausentes.

| Sistema | Estágio | CLRN1 no painel, log₂ | Segunda anotação, log₂ |
|---|---|---:|---:|
| RPGR | D40 | −0,094 | +2,623 |
| RPGR | D90 | −0,851 | insuficiente |
| RPGR | D150 | +0,698 | +1,396 |
| RPGR | D200 | −1,639 | −3,045 |
| PRPF31 | D85 | insuficiente | insuficiente |
| PRPF31 | D285 | −0,329 | −0,341 |

Em RPGR a mudança de direção entre D150 e D200 aparece nas duas anotações. Em D40 a própria escolha de anotação muda o sinal. O agrupamento impede estimar a variação entre organoides. Datas de cultivo não constituem medidas repetidas do mesmo indivíduo. [Fontes, linhagens e cobertura](../fase5/GLIA_RNA.md)

**USH2A e USH1C.** Cada organoide elegível recebe um voto na mediana do grupo, com pelo menos dois organoides por lado. A razão usa as medianas. O cálculo se repete para o painel principal, o filtro estrito e a seleção alternativa por SOX9/VIM. Há 24 combinações de grupo, gene e classificação. Omitimos um organoide por vez, preservando os pisos. O número de omissões elegíveis e os extremos medem sensibilidade, sem interpretação de intervalo de confiança.

Em G8, CLRN1 passa de +0,613 no painel principal (omissões de +0,301 a +1,006) para +0,106 na seleção SOX9/VIM (−0,326 a +0,347). STAT3 no painel principal de G8 também cruza zero ao omitir uma cultura. Os três subclones USH2A compartilham controles, fundo parental e diferenciação. Em USH1C, condição e linhagem se confundem. Os estágios D225 e semana 35 não asseguram maturidade equivalente. Não agregamos estudos, classificações ou controles compartilhados como replicações. [Desenho, controles e limitações](../fase5/continuidade/RNA.md)

Antes de acoplar expressão e função são necessárias medições emparelhadas de identidade celular, sobrevivência e atividade na mesma unidade, com diferenciações e linhagens independentes. RNA de STAT3 não mede fosforilação. RNA de CLRN1 não quantifica suporte glial.

## Reprodução

O [relatório](../../manifests/matrix/tissue.json) registra hashes das cinco tabelas agregadas e do TAR de origem. O modo offline usa essas tabelas e os totais de omissões de IDUA registrados no código. A conferência opcional valida o SHA-256 do [arquivo original](../../manifests/fase5_ext/liso_fontes.csv) antes de processar as oito matrizes com o [leitor histórico](../../scripts/fase5_ext/liso_epr.py). Essa segunda rota foi executada na edição 3.

```sh
python -m retina_matrix.tissue | cmp - manifests/matrix/tissue.json
python -m unittest discover -s tests/matrix -p 'test_tissue.py'
python -m retina_matrix.tissue --source /dados/GSE220155_RAW.tar | cmp - manifests/matrix/tissue.json
```
