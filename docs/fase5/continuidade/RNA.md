# Extensão 5E e 5F · onde o sinal glial muda de direção

**A previsão de queda de CLRN1 em glia putativa falhou em dois novos estudos.** Nos três subclones USH2A e na linhagem USH1C, o contraste foi positivo. O sentido persistiu com filtros mais estritos e com a retirada de um organoide por vez. Os controles compartilhados, uma única diferenciação em USH2A e a incerteza de classificação limitam a conclusão às culturas observadas.

**Ressalva da revisão.** Ao combinar a seleção alternativa SOX9/VIM com a omissão de um organoide por vez, o contraste de G8 passa a variar de −0,326 a +0,347 log₂. Os outros três permanecem positivos. Esse diagnóstico posterior distingue o sinal principal da sua estabilidade e limita a conclusão sobre G8. [Parecer e contra-análise](PARECER.md)

Nos dois sistemas humanos de ASCL1, houve mais perfis com marcadores neuronais. A magnitude variou fortemente com a profundidade de leitura. A detecção simultânea de marcadores de suporte foi rara até nos controles. **O teste sobre conservação do suporte glial ficou inconclusivo.**

[Protocolo e adendo](PROTOCOLOS/RNA.md) · [Fontes e direitos](../../../manifests/fase5_ext/rna_fontes.csv) · [Unidades](../../../manifests/fase5_ext/rna_unidades.csv) · [Tabelas](../../../resultados/fase5_ext/rna/) · [Estudos anteriores](../GLIA_RNA.md)

![CLRN1 em 21 organoides e teste de profundidade nas culturas humanas](../../../resultados/fase5_ext/rna/glia.png)

## 5F · uma previsão derivada de RPGR e PRPF31

Nos últimos tempos disponíveis, o contraste de CLRN1 em glia de Müller pelo mesmo painel de oito classes foi −1,639 em RPGR D200 e −0,329 em PRPF31 D285. RPGR já mostrara uma inversão entre D150 e D200. Testamos se a queda dos últimos tempos se repetia em duas outras etiologias. A comparação é de **direção** entre estudos. Dias de cultivo, protocolo, sequência da diferenciação e plataforma não fixam a mesma maturidade. Mantivemos intacta a [deduplicação das 20 colunas RDH12](../../../resultados/fase4/rna/rdh12_duplicatas.csv). O RNA de tecido misto em VST não entrou nas razões de classe.

A análise foi especificada em `aa2e810` depois da leitura dos artigos e antes dos valores das matrizes. Para cada organoide, somamos as contagens de cada gene nas células atribuídas a uma classe e dividimos pelo total de UMI de RNA nessa classe em milhões. Cada organoide com ≥20 células da classe teve o mesmo peso no cálculo da mediana do seu grupo. O contraste é log₂[(mediana alterada + 1)/(mediana controle + 1)], com ≥2 organoides e mediana ≥1 CPM em cada lado. Os extremos abaixo medem a influência da omissão de um organoide, sem interpretação de intervalo de confiança. O diagnóstico SOX9/VIM foi registrado em `08ce139` após os resultados iniciais de `94efa8c`.

| Estudo e grupo | Organoides principais, alterado / controle | CLRN1 mediano, CPM | CLRN1 log₂ | Extremos das omissões | CLRN1 estrito | CLRN1 SOX9/VIM | STAT3 log₂ principal |
|---|---:|---:|---:|---:|---:|---:|---:|
| USH2A B7 | 3 / 4 | 24,49 / 4,38 | +2,245 | +1,991 a +2,554 | +2,273 | +1,862 | +0,198 |
| USH2A E11 | 4 / 4 | 11,95 / 4,38 | +1,268 | +1,014 a +1,577 | +1,076 | +0,966 | +0,159 |
| USH2A G8 | 3 / 4 | 7,22 / 4,38 | +0,613 | +0,301 a +1,006 | +0,759 | +0,106 | +0,130 |
| USH1C-1 | 3 / 4 | 80,65 / 56,62 | +0,503 | +0,305 a +0,718 | +0,467 | +0,460 | +1,167 |

[Contrastes](../../../resultados/fase5_ext/rna/contrastes.csv) · [Contagens e denominadores](../../../resultados/fase5_ext/rna/pseudobulk.csv) · [Seleção alternativa](../../../resultados/fase5_ext/rna/sox9_vim_contrastes.csv)

**USH2A.** [Valenzano et al.](https://pubmed.ncbi.nlm.nih.gov/41751772/), [GSE290344](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE290344), D225. Os 14 organoides pertencem a **um fundo parental, uma diferenciação e uma corrida**. Os três subclones 13KO compartilham os quatro controles. A tabela S1 identifica a linha parental LUMC0004iCTRL10 e os subclones E11, G8 e B7. Atribuímos os quatro códigos restantes 4.10 ao controle pela correspondência com essa nomenclatura e o desenho da série. A imunohistoquímica em mais lotes não multiplica os lotes de RNA. Os autores relatam ainda uma região candidata a alteração fora do alvo sem confirmação completa.

O GEO contém contagens de RNA e 14 etiquetas de origem por código de barras. Os GSM são leituras complementares da mesma corrida. O filtro de RNA reteve 57.329 perfis dos 3.595.323 códigos de entrada. Nossa regra de dominância das etiquetas atribuiu 14.103 perfis no filtro principal e 10.318 no estrito. **43.226 perfis com qualidade de RNA suficiente foram excluídos pela regra principal de etiqueta.** É uma seleção local conservadora com risco de retenção diferencial, sem equivalência garantida com as atribuições dos autores. E11 contribuiu com 1.379 perfis principais contra 4.904 para B7. No filtro estrito, um organoide E11 caiu abaixo do mínimo glial. Dos perfis principais, 2.584 receberam o rótulo glial e 3.915 ficaram sem classe. Os controles gliais tinham de quatro a 29 UMI de CLRN1 por organoide. Baixas contagens aumentam a fragilidade das razões.

**USH1C.** [Wenck et al.](https://pubmed.ncbi.nlm.nih.gov/42426189/), [GSE337805](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE337805), semana 35. Sete organoides de duas linhagens, quatro controles e três USH1C-1 segundo a figura 2 e os arquivos GEO. A segunda linhagem familiar descrita em ensaios do artigo não integra esse contraste. Sem vínculo suficiente com diferenciações independentes. Condição e linhagem permanecem confundidas. A tecnologia utiliza sondas. Nosso filtro absoluto de genes e fração mitocondrial reteve 16.385 perfis principais e 8.682 estritos, contra 19.173 na análise publicada com outro filtro. Entre os principais, 2.309 foram classificados como glia e 5.335 ficaram sem classe. Não reproduzimos o agrupamento dos autores.

**O que pode explicar o sinal.** Em G8, a fração mediana de UMI atribuída à glia caiu de 30,6% para 16,8%. O contraste de CLRN1 foi +0,613 na classe e −0,103 no conjunto, com extremos de omissão incluindo zero no conjunto. Em USH1C, a contribuição glial aumentou de 15,3% a 35,0%, com contraste global +1,408. As medianas por organoide não constituem uma decomposição aditiva. Na seleção alternativa de perfis com SOX9 e VIM, sem usar o painel original, as quatro direções gliais persistiram. A mediana do índice de Jaccard entre as classificações foi só 0,373 em USH2A e 0,445 em USH1C. A alternativa inclui possíveis progenitores. A separação glial continua incerta e a classificação pode ser afetada pela própria doença.

[Composição](../../../resultados/fase5_ext/rna/composicao.csv) · [Sobreposição dos rótulos](../../../resultados/fase5_ext/rna/sox9_vim.csv) · [Cobertura](../../../resultados/fase5_ext/rna/cobertura.csv)

**Mistura de identidades.** Em USH1C, o contraste de CLRN1 em bastonetes putativos foi +2,312, mas a referência teve mediana de apenas 1,197 CPM. Na direção inversa, o grupo glial de controle incluiu RHO com mediana de 78,33 CPM e GNAT1 com 32,96. Esses sinais cruzados exigem considerar RNA ambiente, dupletos, estados imaturos e classificação imperfeita antes de atribuir expressão a uma célula específica. Em USH2A, só um controle alcançou 20 cones no filtro principal, impedindo os contrastes nessa classe. Em bastonetes putativos G8, STAT3 teve sinal negativo (−0,046), enquanto na glia foi positivo (+0,130). Sinais próximos de zero são frágeis.

**Outros alvos.** STAT3 em G8 inverte a direção ao retirar um organoide, com extremos de −0,037 a +0,205. Em glia, LDHB e TXNIP têm sinais positivos nos três subclones e negativos em USH1C. LDHA ficou abaixo do piso na glia de USH1C, onde um símbolo presente na matriz de sondas não garante mensuração informativa. LDHA em USH2A também não concordou entre subclones. IFITM3 foi positivo nos quatro contrastes principais, com omissões que atravessam zero em E11 e B7. Esses achados exploratórios convivem com maturação desigual e respostas de estresse. RNA não mede fosforilação de STAT3, metabolismo mitocondrial ou fluxo. Dos 352 contrastes de genes, classes e filtros, 66 falharam por falta de unidades e 19 pelo piso de expressão. As repetições de filtros e controles não contam como novas replicações.

**Limite mecanístico.** [Zhang et al.](https://pubmed.ncbi.nlm.nih.gov/42545893/) descrevem disfunção mitocondrial associada a variantes do próprio CLRN1 em USH3A em modelos celulares e organoides. O texto integral declara restrições de privacidade ou ética à disponibilização da matriz. Não solicitamos nem acessamos esses dados. O estudo dá fundamento a medir função glial em paralelo ao RNA. Não permite atribuir o efeito de variantes patogênicas de CLRN1 ao aumento de seu transcrito em USH2A ou USH1C. Para enfrentar essa distinção faltam diferenciações replicadas de mais de um fundo isogênico, identificação celular independente dos marcadores de suporte, quantidade de proteína e leitura funcional glial na mesma unidade. A análise não usa participantes de RUSH2A.

## 5E · separar detecção de estado, destino e função

Em vez de repetir os contrastes de Lee, verificamos a coexistência de marcadores em dois estudos distintos. Exigimos pelo menos dois genes detectados por painel, sem selecionar previamente pela expressão glial. O painel neuronal usa DCX, STMN2, ELAVL3 e TUBB3. O de suporte usa GLUL, RLBP1 e SLC1A3. ASCL1 não é usado como marcador de sucesso de sua própria indução.

| Origem e leitura | Positivos neuronais, ASCL1 / GFP | Contraste, pp | Filtro estrito, pp | Neuronal e suporte, ASCL1 / GFP | Contraste de ciclo, pp |
|---|---:|---:|---:|---:|---:|
| Glia de organoide, RNA nuclear | 21/994 e 4/2.758 | +1,968 | +1,789 | 0 e 0 | +15,723 |
| Glia de retinosfera, RNA celular | 1.033/4.517 e 222/4.322 | +17,733 | +16,877 | 4 e 3 | +10,697 |

[Wohlschlegel et al.](https://pubmed.ncbi.nlm.nih.gov/38039971/) · [GSE246169](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246169) · [Perfis](../../../resultados/fase5_ext/rna/estados.csv) · [Contrastes](../../../resultados/fase5_ext/rna/estados_contrastes.csv)

Há uma biblioteca por condição e origem. O texto descreve aproximadamente cinco dias após exposição no organoide e oito na retinosfera de origem fetal. A imagem de seis dias e a eletrofisiologia são leituras próprias. Culturas dissociadas, maturação, método e tempo diferem. O sinal duplo não aumentou nos dois sistemas e a fração de suporte nos controles foi de apenas 0,544% e 1,226%. Assim, a ausência de sinal duplo não identifica perda de suporte funcional. Mesmo os perfis neuronais que coexpressam ciclo podem incluir dupletos. O artigo documenta propriedades elétricas em outras leituras. Falta correspondência perfil a perfil com atividade elétrica e integração em circuito.

**Profundidade, diagnóstico posterior.** As medianas de UMI nas culturas ASCL1 superaram as respectivas referências. Nos perfis com ≥2.000 UMI, o contraste neuronal observado foi de +2,083 pp no primeiro sistema e +18,028 pp no segundo. Sob subamostragem sem reposição para 2.000 UMI, os contrastes esperados foram +0,481 e +7,458 pp. A direção sobrevive, mas a magnitude depende da captura. O cálculo usa a probabilidade hipergeométrica complementar de observar zero ou apenas um gene do painel por perfil. Não trata essa expectativa como medição de outra amostra.

[Profundidade e denominadores](../../../resultados/fase5_ext/rna/profundidade.csv) · [Sensibilidade à captura](../../../resultados/fase5_ext/rna/profundidade_contrastes.csv)

**YAP em glia murina rastreada.** [Laserna et al.](https://pubmed.ncbi.nlm.nih.gov/42318179/), [GSE322628](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE322628). Aos 56 dias, 21 retinas YAP5SA e 16 controles foram agrupadas por braço. Três arquivos expostos e dois controles forneceram 11.737 perfis após o filtro principal. A média das frações por arquivo positiva para suporte foi de 71,52% e 68,44%, respectivamente. Para marcadores bipolares foi de 0,955% e 3,473%. **Todos os 359 positivos bipolares do controle vieram de um arquivo.** Ao omitir um arquivo por vez, o contraste bipolar variou de −5,992 a +0,955 pp. Este diagnóstico [de influência](../../../resultados/fase5_ext/rna/yap_omissoes.csv) não permite sustentar a direção negativa. A amostra de RNA de células tdTomato+ inclui células que podem não ter se dividido. A população EdU+ usada em outras leituras do artigo é diferente. Não há contradição direta com a observação de uma pequena população de filhas semelhantes a bipolares.

A remoção de uma barreira, entrada no ciclo, detecção de marcadores, manutenção do suporte e produção de uma saída funcional são perguntas distintas. Esses conjuntos não testam diretamente o bloqueio de PROX1 nem a transferência intercelular de proteína. Sem dados ligados de estado inicial, linhagem, destino e função, não é possível estimar probabilidades de transição ou determinar se o estado permissivo é necessário. A evidência externa restringe a interpretação do RNA e não estabelece regeneração em RP humana.

## Reprodução

Busca dirigida no PubMed por `("retinal organoids" OR "retinal organoid") AND ("retinitis pigmentosa" OR "rod-cone dystrophy") AND ("scRNA-seq" OR "single-cell" OR "isogenic" OR "RNA-seq")` e consulta dos PMIDs de ASCL1 e YAP da Fase 5. Seleção pela disponibilidade de matrizes compactas, controles, tempo e unidades. Consulta do texto primário via PubMed e XML do PMC, do suplemento USH2A e dos registros e arquivos do GEO. As cinco publicações consultadas são de acesso aberto. Os termos dos artigos não foram automaticamente atribuídos às matrizes. Publicam-se somente código, agregados e metadados.

Na raiz do projeto, com Python 3.12 e [requisitos da Fase 5](../../../scripts/fase5/requirements.txt), usar o ambiente externo `../rp5-env`. O cache padrão é `../scratch/rna_ext` e pode ser configurado via `RNA_EXT_CACHE`. A opção `--obter` recupera apenas as entradas numéricas ausentes. Omiti-la para repetir com o cache conferido. Em execução local com cache, a análise e a figura levaram cerca de 17 s e o pico foi de 4,53 GiB. Acesso sem custo de aquisição, 879.616.156 bytes de matrizes, etiquetas e arquivos de apoio numérico, sem FASTQ. Os 11 CSV, a figura e o manifesto de unidades foram reproduzidos byte a byte.

```sh
export OPENBLAS_NUM_THREADS=1
../rp5-env/bin/python scripts/fase5_ext/rna_ext.py --obter
../rp5-env/bin/python scripts/fase5_ext/rna_figura.py
../rp5-env/bin/python -m unittest discover -s tests/fase5_ext -p 'test_rna*.py' -v
```

Os testes offline verificam limites de QC e etiquetas, duplicidade e ausência de símbolos, denominadores, omissões, conservação do número de perfis, partição dos estados, a fórmula de profundidade por enumeração exata em um exemplo pequeno e os oito contrastes gliais de CLRN1 a partir dos pseudobulks. A reprodução de agregados não valida a identidade biológica de cada célula.
