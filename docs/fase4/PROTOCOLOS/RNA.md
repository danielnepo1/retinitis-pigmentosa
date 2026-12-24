# RNA · protocolo da Fase 4

Registrado em 24/12/2026, após auditoria das fontes e antes de executar os novos contrastes. Os sinais históricos CLRN1/STAT3 já eram conhecidos; esta especificação não torna a análise retrospectiva uma validação cega.

## Unidade e perguntas

1. Revalidar identidade das 20 colunas RDH12 em GSE271751/GSE283720. Contar controles/AD uma só vez; manter VST separado de CPM.
2. Descrever CLRN1 e STAT3 por etiologia, tempo, classe e piso de expressão (0, 1 e 5 CPM), sem combinar magnitudes entre escalas.
3. Em PRPF31 GSE307923, há quatro pools (WT/MUT × D85/D285), cada pool reunindo seis organoides de três diferenciações. A unidade recuperável é o pool; um doador/linhagem por genótipo e n=1 por condição/tempo. Nenhuma célula ou diferenciação perdida no pool será réplica inferencial.
4. Separar mudanças de composição recuperada e expressão dentro da classe; não chamar RNA de fluxo metabólico, atividade proteica, sobrevivência ou eficácia.

## Piloto e acesso

Reutilizar caches com SHA-256 conferido. Piloto: genes e matriz WT D85 (~23,3 MB); inspecionar dimensões, integer counts, células com genes detectados e memória. Expandir para quatro matrizes apenas se o total comprimido continuar abaixo de 160 MB e execução/memória local forem moderadas. Não baixar FASTQ, atlas saudáveis completos (~943 MB) ou RPGR RDS de 1,48 GB. Atlas: reutilizar resumos doador×classe públicos com seus manifestos. RPGR: metadados e limites de acesso/custo, sem alegar reanálise de expressão.

## Pré-processamento PRPF31 exploratório

Contagens não negativas inteiras. QC principal: pelo menos 200 genes e no máximo 10% de UMI mitocondriais; sensibilidade: 500 genes e 5%. Não reproduz SoupX/EmptyDrops/DoubletFinder; manter explicitamente essa limitação. Agregação esparsa por pool×classe, biblioteca completa como denominador. Mínimo 20 células por classe para expressão. CPM = 10^6 × soma de contagens do gene / soma de todas as contagens do pool×classe. Contraste log2[(MUT CPM+1)/(WT CPM+1)].

Anotação conservadora por painéis fixos independentes de CLRN1/STAT3: bastonetes NRL/GNAT1/GNGT1; cones ARR3/GNAT2/GUCA1C; glia de Müller RLBP1/GLUL/SLC1A3; ganglionares SNCG/POU4F2/ISL1; bipolares VSX1/GRIK1/TRPM1; amácrinas GAD1/GAD2/TFAP2A; horizontais ONECUT1/ONECUT2/LHX1; progenitores VSX2/SOX2/MKI67. A classe requer >=2 marcadores detectados, escore médio log1p(CPM) >=1 e margem >=1 sobre a segunda classe. Demais células: não classificadas. Anotação é hipótese por marcadores, não equivalente aos rótulos de referência dos autores. RLBP1/GLUL também mudam com maturação; relatar sensibilidade e abstenção.

## Módulos fixos e multiplicidade

- Metabolismo: BSG SLC2A1 TXNIP NXNL1 HK2 PKM LDHA LDHB SLC6A6.
- Estresse oxidativo: NFE2L2 KEAP1 SOD1 SOD2 CAT GPX1 HMOX1.
- Glia: GLUL RLBP1 GFAP AQP4 SOX9 CLRN1.
- Fototransdução: ARR3 GNAT2 CNGB3 PDE6C RHO GNAT1 PDE6B SAG.
- Inflamação: STAT3 IL6 TNF CCL2 NFKB1 RELA.

Relatar cobertura e mediana dos contrastes dos genes mapeados; exigir pelo menos três genes para resumo. Módulos são resumos descritivos, não conjuntos exclusivos nem fluxos. Não executar testes de DE com células como réplicas. Nas fontes sem replicação independente recuperável, p e q ficam ausentes com motivo explícito; multiplicidade não é resolvida fabricando p. Caso surjam réplicas independentes suficientes, qualquer análise inferencial exigirá protocolo adicional e BH global na família gene×tipo×tempo, incluindo resultados negativos. Nesta execução, não há família inferencial elegível.

## Robustez e classificação

Leave-one-dataset-out direcional: RP2 GSE148300, PRPF31 bulk GSE206529 e RDH12 deduplicado. Cada série conta uma vez; dois tempos/controles compartilhados não são replicações. Consistência requer direção uniforme em todos os contrastes elegíveis; divergência registra sinais opostos; insuficiência registra ausência, piso/QC ou falta de unidades. CEP290 tratado é contraste farmacológico separado. Novo scRNA é uma extensão descritiva, sem misturar suas escalas de composição/CPM aos VST ou ao bulk.

Artefatos previstos: fontes com hashes, manifestos de unidade recuperável e campos ausentes explícitos, auditoria RDH12, mapa gene×tipo×tempo×etiologia, filtros, módulos, LODO, tabelas e gráficos separados de composição e expressão. Testes unitários: contagens inválidas, denominador CPM, abstenção, independência/deduplicação, filtros e escalas. Não alterar produtos históricos.
