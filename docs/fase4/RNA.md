# RNA · Fase 4

**Os dados examinados não sustentam uma resposta universal de CLRN1 e STAT3 na RP.** A reprodução dos dados anteriores confirma a divergência em RDH12. A extensão a quatro bibliotecas PRPF31 mostra sinais dependentes de tempo, filtro e grupo celular putativo. A informação recuperável não permite inferência entre pacientes: há um único pool por condição e tempo. Grande parte das células não recebeu classe na anotação conservadora.

O [protocolo](PROTOCOLOS/RNA.md) foi congelado antes dos novos contrastes, após auditoria das fontes. Os resultados históricos já eram conhecidos. Os arquivos anteriores foram preservados; os novos produtos estão em [resultados/fase4/rna](../../resultados/fase4/rna/).

## Fontes, direitos e unidades

| Fonte | Acesso e unidade recuperável | Decisão desta execução |
|---|---|---|
| Bellapianta et al., PMID 41595581; GSE307923; PRJNA1327834 | Quatro pools, WT/MUT × D85/D285. Seis organoides de três diferenciações foram reunidos em cada pool; linhagens WTSIi004-A e UNEWi004-A; lote GEO 202404. | Quatro matrizes esparsas e arquivos de genes processados. Artigo CC BY 4.0; GEO público sem licença de dados específica no registro. |
| Li et al., PMID 39592612; SRP535874; Figshare 10.6084/m9.figshare.26240633.v5 | Oito bibliotecas, D40/90/150/200, apenas dois BioSamples. Uma linhagem afetada e controle DYR0100. O estudo descreve 2–3 organoides coletados por tempo. | Metadados confirmados, sem reanálise do RDS de 1.480.039.867 bytes ou FASTQ. DataCite declara CC BY 4.0 para o depósito; API Figshare retorna licença nula. O artigo tem licença diferente, CC BY-NC-ND 4.0. |
| Lane et al., PMID 32531192; GSE148300 | RP2, D150, 3 controles, 2 KO e 3 R120X. Culturas não equivalem a oito doadores; KO é isogênico do controle. | Reproduzido a partir de contagens, CPM por biblioteca inteira. Artigo CC BY 4.0. |
| Rodrigues et al., PMID 35974011; GSE206529 | PRPF31, D100/D130; culturas, clones e controles compartilhados; RPE separado. | Contagens reanalisadas descritivamente. Artigo CC BY 4.0. |
| Méjécase et al., PMIDs 40365019 e 42884126; GSE271751/GSE283720 | Mesmas 20 colunas WT/AD; segunda série acrescenta quatro AR. Códigos A1/A2 não garantem doadores independentes. | SHA-256 e valores conferidos; VST mantido, sem conversão para CPM. Artigos CC BY 4.0. |
| Kim et al., PMID 42183349; GSE327431 | CEP290, 5 culturas HAL e 5 veículo da mesma linhagem PEN1B; PEN8E é controle distinto. | Contraste farmacológico separado de etiologia. CPM publicado. Preprint CC BY 4.0; não demonstra eficácia clínica. |
| Menon et al., PMID 31653841, GSE137537; Yan et al., PMID 32555229, GSE148077 | Atlas saudáveis, 3 e 7 doadores, 105.073 células de entrada; resumos históricos por doador×classe. | Reutilizados resumos agregados e versões do CELLxGENE. Sem novo download dos sete H5AD (842,7 MB). Artigos CC BY 4.0; a licença do artigo não foi automaticamente atribuída ao serviço. |

URLs, versões, transformações e SHA-256 estão em [rna_fontes.csv](../../manifests/fase4/rna_fontes.csv). Os metadados brutos ficam no cache externo. [Amostras GEO](../../manifests/fase4/rna_amostras_geo.csv), [unidades scRNA](../../manifests/fase4/rna_unidades_sc.csv), [unidades bulk](../../manifests/fase4/rna_unidades_bulk.csv), [RDH12 deduplicado](../../manifests/fase4/rna_unidades_rdh12.csv) e [RPGR](../../manifests/fase4/rna_unidades_rpgr.csv) expõem os campos não resolvidos.

Foram recuperados 109 registros GSM, incluindo registros repetidos de RDH12 entre séries. O vínculo por título/descrição recuperou 88 de 89 colunas utilizadas. A coluna `4137c9p31.D130_new.bam` não teve correspondência inequívoca e permanece não resolvida; não se inventou réplica. `BioSample`, clone, passagem ou nome de biblioteca não são substitutos automáticos de doador. Três diferenciações misturadas no pool PRPF31 não podem ser recuperadas como três réplicas estatísticas.

## Reprodução do histórico e RDH12

As 20 colunas compartilhadas entre GSE271751 e GSE283720 têm cabeçalhos idênticos e valores idênticos em **21.862 genes**. Foram contadas uma vez, com quatro colunas AR adicionais. A auditoria está em [rdh12_duplicatas.csv](../../resultados/fase4/rna/rdh12_duplicatas.csv).

Os 144 efeitos de genes do painel que também existem nos contrastes históricos RP2/PRPF31 foram reproduzidos com diferença máxima de 0,000004985, compatível com o arredondamento histórico de cinco casas. [Conferência numérica](../../resultados/fase4/rna/reproducao_historica.csv).

CLRN1 permanece aumentado nos contrastes RP2/PRPF31 bulk elegíveis com piso 1 CPM, e reduzido em RDH12 (AD −0,650 VST; A1 −0,814; A2 −0,508; AR −0,585). STAT3 tem sinais diferentes entre A1 e A2. No diagnóstico [leave-one-dataset-out](../../resultados/fase4/rna/leave_one_dataset_out.csv), retirar RDH12 recupera concordância positiva entre RP2/PRPF31; retirar qualquer um desses dois não remove a divergência. Isso identifica dependência do conjunto, não validação externa independente nem estimativa combinada entre escalas.

## Extensão PRPF31 por classe e tempo

A soma exata dos sete H5AD é 842.685.743 bytes; corrige a estimativa aproximada de ~943 MB registrada na auditoria/protocolo, sem alterar a decisão de acesso.

O piloto WT D85 leu 41.157 genes × 1.107.949 barcodes; 6.381.059 valores não nulos ocuparam 76,7 MB na representação CSR. A expansão consumiu aproximadamente 131 MB comprimidos de genes e matrizes, sem baixar barcodes, tar completo ou FASTQ. O tempo do piloto fica no cache, separado dos resultados determinísticos.

| Pool | Células QC principal | Não classificadas | Células QC estrito |
|---|---:|---:|---:|
| WT D85 | 3.036 | 2.814 (92,7%) | 1.219 |
| MUT D85 | 8.372 | 7.076 (84,5%) | 3.857 |
| WT D285 | 4.963 | 3.031 (61,1%) | 2.830 |
| MUT D285 | 2.182 | 1.542 (70,7%) | 938 |

QC principal: ≥200 genes e ≤10% de UMI mitocondriais; sensibilidade: ≥500 e ≤5%. Exige-se dois marcadores e margem de escore para uma classe; CLRN1/STAT3 nunca entram na anotação. Menos de 20 células por classe em qualquer pool impede o contraste. A classificação por painel não reproduz a integração Azimuth/UCSC dos autores e não desconta RNA ambiente ou remove doublets como SoupX/DoubletFinder. A elevada abstenção e diferenças de qualidade impedem estimar a verdadeira composição da cultura.

![Composição recuperada, incluindo a fração não classificada](../../resultados/fase4/rna/composicao.png)

Os grupos putativos de bastonetes representam 31,3% das células QC em WT D285 e 25,0% em MUT D285; cones representam 2,5% e 1,0%. São frações capturadas pelo painel após QC, não percentuais de células sobreviventes ou prova de degeneração. A [tabela de composição](../../resultados/fase4/rna/composicao.csv) preserva numeradores, denominadores, filtros e abstenção.

![Expressão dos alvos em grupos elegíveis, separada de composição](../../resultados/fase4/rna/expressao.png)

Exemplos em log2[(CPM MUT+1)/(CPM WT+1)], piso 1 CPM:

| Grupo putativo e tempo | CLRN1 | STAT3 | Sensibilidade |
|---|---:|---:|---|
| Ganglionares D85 | +1,726 | +0,615 | Direção mantida no QC estrito. |
| Glia de Müller D85 | Insuficiente | +0,427 | CLRN1 tem zero contagem WT; razão com pseudocontagem não supera piso 1 CPM. |
| Bastonetes D285 | +0,254 | −0,004 | STAT3 passa a +0,009 no QC estrito: sinal próximo de zero e instável. |
| Glia de Müller D285 | −0,329 | −0,254 | Direção mantida no QC estrito; CLRN1 não aumenta universalmente nessa classe. |
| Cones D285 | Insuficiente | −1,225 | CLRN1 ausente nos dois pools; grupo MUT cai abaixo de 20 células no QC estrito. |

O [mapa dos alvos](../../resultados/fase4/rna/mapa_alvos.csv) inclui combinações sem contraste e motivo explícito. Em [sensibilidade_alvos.csv](../../resultados/fase4/rna/sensibilidade_alvos.csv), 65 de 108 combinações gene×tipo×tempo×piso são insuficientes, 40 mantêm direção e 3 divergem. As três divergências são o mesmo caso STAT3/bastonetes/D285 nos três pisos, não três replicações. Grupos não classificados permanecem separados. A presença de sinal em ganglionares pode envolver RNA ambiente; não estabelece localização funcional de CLRN1.

## Módulos, multiplicidade e alcance

Os cinco painéis foram fixados no protocolo: metabolismo, estresse oxidativo, glia, fototransdução e inflamação. A [cobertura](../../resultados/fase4/rna/cobertura_modulos.csv) registra símbolos e Ensembl efetivamente presentes. O mapeamento usa primeiro a fonte histórica e, quando ausente, o identificador no arquivo de genes PRPF31. Isso não equivale a harmonização completa de anotações. A [tabela de módulos](../../resultados/fase4/rna/modulos.csv) contém 440 resumos estratificados; 22 não têm três genes elegíveis. A mediana dos contrastes é descritiva e preserva VST separado de CPM.

Não foram calculados p ou q de DE: não há réplicas independentes recuperáveis suficientes para essa família. Aplicar BH a p de células tratadas como pacientes não corrigiria pseudorreplicação. Os campos p/q permanecem vazios e acompanhados de motivo, conforme protocolo. Múltiplos filtros, tipos e tempos não são confirmação independente. Os conjuntos glia/fototransdução compartilham marcadores de anotação e não constituem validação independente desses rótulos. Nenhum RNA ou módulo representa diretamente fluxo de glicose/lactato, atividade de STAT3, proteína CLRN1, função visual ou tratamento.

Nos atlas saudáveis, usam-se apenas os resumos publicados por doador×classe. Macroglia de GSE137537 não foi equiparada à glia de Müller de GSE148077; periferia não foi somada ao conjunto. Os seis H5AD de GSE148077 são partições por classes disjuntas, confirmadas pela API CELLxGENE. O [extrato dos alvos](../../resultados/fase4/rna/atlas_alvos.csv) preserva contagem de doadores e detecção, sem alegar nova reprodução dos H5AD.

## Comandos e limites operacionais

Bibliotecas: Python, NumPy, SciPy e Matplotlib; versões efetivas em [execucao.csv](../../resultados/fase4/rna/execucao.csv). Nenhuma API paga, dado restrito, inferência por célula ou reprocessamento FASTQ foi utilizado. `RNA_CACHE` define o cache de RNA e `RP_CACHE_ROOT` a raiz de caches históricos; padrões são pastas irmãs do repositório. Os hashes dos manifests são conferidos mesmo para arquivos já existentes. Falha de hash provoca nova tentativa de obter a fonte esperada ou interrupção, nunca aceitação silenciosa.

```sh
python3 scripts/fase4/rna.py --pilot
python3 scripts/fase4/rna.py --run
python3 scripts/fase4/rna_manifest.py
python3 scripts/fase4/rna_report.py
python3 -m unittest discover -s tests/fase4 -p 'test_rna*.py' -v
```

Os testes verificam denominador CPM, valores inválidos, abstenção, exclusão dos alvos da anotação, mínimo de cobertura, omissão de séries inteiras, identidade RDH12, soma de composição, unidades, filtros e separação de escalas. A reprodução em cópia usa o mesmo cache com hashes e compara os produtos; `python3 scripts/fase4/rna_report.py --compare-root CAMINHO_DA_COPIA` registra a comparação em [reproducibilidade.csv](../../resultados/fase4/rna/reproducibilidade.csv), agora incluindo a lista fixa de hashes; logs de duração ficam fora dos resultados. O estudo RPGR continua apenas auditado por metadados nesta execução. Dados anotados menores, preservando pool/linhagem e raw counts, seriam a próxima entrada útil; novas inferências entre pacientes exigiriam novas linhagens independentes.
