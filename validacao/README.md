# Reprodução e controle de qualidade

Edição congelada em 24/12/2026 UTC. Os scripts usam caminhos relativos ao repositório. Os dados públicos brutos ficam nas pastas irmãs `fontes` e `fase2cache`, fora do Git. Não publique dados de pessoas, credenciais, matrizes com identificadores individuais ou textos protegidos. Os arquivos de curadoria usam tabulação e UTF-8. As tabelas calculadas usam vírgula e ponto decimal. Abra identificadores e símbolos como texto.

## Verificar esta edição sem rede

Os dois comandos abaixo usam a biblioteca padrão do Python. Execute a partir da raiz do repositório, com as asserções habilitadas.

```sh
python3 scripts/verificar.py
python3 scripts/verificar_fase2.py
```

O primeiro verifica a coleção inicial e a extração de resultados. O segundo confere identificadores, exclusão de retratações, citações, destinos locais e âncoras, ligações entre tabelas, filtros dos organoides, marcadores de sensibilidade, direção no teste externo, correspondência entre dados e painel e o arquivo PDF. Recalcula os 2.837 testes hipergeométricos por combinatória e os valores ajustados, além das sobreposições em dois limites. São testes de consistência e reprodução computacional, sem validação clínica.

O [painel](../Painel.html) e as quatro páginas de curadoria podem ser reconstruídos com `python3 scripts/rede.py` seguido de `python3 scripts/painel.py`. Edite os arquivos TSV de origem antes de gerar os respectivos README. Para a verificação visual, usamos Chromium com Playwright 1.62.0 e pypdf 6.21.4. O primeiro programa testa navegação a 375 e 1.280 pixels sem acessar a rede. O segundo imprime o [HTML do relatório](../relatorios/cruzamentos.html) em cinco páginas A4 e confere margens e links.

```sh
python3 scripts/testar_painel.py
python3 scripts/relatorio.py
```

## Refazer a coleta em outra edição

Use uma cópia em pasta nova, com os dois diretórios irmãos vazios. As respostas são armazenadas localmente. Copiar caches antigos para uma nova edição mistura datas e pode reaproveitar uma consulta cujo texto mudou. Atualize primeiro a [base inicial](../docs/metodo.md) se necessário. Em Python 3.12, as versões testadas das bibliotecas científicas estão no arquivo de requisitos.

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/ampliar.py
python3 scripts/fontes_fase2.py
python3 scripts/genes.py
python3 scripts/matrizes.py
python3 scripts/expressao.py
python3 scripts/organoides.py
python3 scripts/triagem.py
python3 scripts/rdh12.py
python3 scripts/rede.py
python3 scripts/painel.py
```

O PubMed é consultado pelas [expressões](../literatura/consultas.tsv) e por seleção manual. O coletor recusa truncamento de resultados e confere os PMIDs. Em uma atualização, investigue mudanças, retratações, duplicatas, preprints e datas de publicação antecipada. Revise a curadoria, textos, painel, PDF e testes antes de publicar outros totais.

## Métodos e proveniência

- [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/api) fornece 36 registros selecionados, com 25 sobrepostos aos 330 iniciais. Total de 341 NCTs. O conjunto de 36 é dirigido, sem pretensão de representar todos os ensaios externos. Os campos de resultado indicam depósito na plataforma. Participantes planejados e efetivos estão discriminados. A extração detalhada de valores por braço da fase inicial permanece restrita ao seu próprio recorte.
- [Open Targets](https://platform.opentargets.org/) fornece as associações consultadas com 12 [identificadores MONDO](../outras-doencas/condicoes.tsv). Endpoints e campos ficam em [fontes_fase2.py](../scripts/fontes_fase2.py). [PubChem](https://pubchem.ncbi.nlm.nih.gov/) e [ChEMBL](https://www.ebi.ac.uk/chembl/) identificam moléculas. Uma identidade química não informa potência, biodisponibilidade ocular ou uso clínico.
- [HGNC](https://www.genenames.org/), [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/), [Reactome](https://reactome.org/) via [Enrichr](https://maayanlab.cloud/Enrichr/) e [MSigDB](https://www.gsea-msigdb.org/gsea/msigdb/) subsidiam o painel genético e os testes de vias. URLs versionadas das coleções em [genes.py](../scripts/genes.py). O repositório guarda os resultados de interseção, sem redistribuir bibliotecas completas. Consulte as condições de uso de cada fonte.
- [CELLxGENE](https://cellxgene.cziscience.com/) fornece sete H5AD. [Lista de versões](../expressao-genica/matrizes.csv) com links, tamanho e SHA-256. Contagens inteiras primárias em X ou raw/X, mapeamento Ensembl, soma por pessoa e classe, normalização por todas as contagens dessa pessoa e classe, mínimo de 20 células e duas pessoas por resumo. A frequência detectada é a mediana entre pessoas da fração de células com contagem positiva. A análise regional recalcula os filtros. A categoria macroglial fica separada de Müller.
- [GEO](https://www.ncbi.nlm.nih.gov/geo/) fornece as [matrizes de modelos](../expressao-genica/geo.csv) e [séries RDH12](../expressao-genica/rdh12_fontes.csv). Os scripts verificam SHA-256. Em RP2 e PRPF31, usamos contagens por milhão por biblioteca e a ordem de grupos dos metadados GEO. Em CEP290 usamos CPM publicadas, somente a linhagem afetada. Em RDH12 usamos VST publicado. [Racional e limitações](../expressao-genica/README.md).
- A busca de contexto de citações no scite retornou erro de parâmetros. Não foram produzidos índices de apoio ou refutação dessa plataforma. Os contrapontos provêm da leitura dirigida das publicações, resumos e registros indicados. Não houve revisão sistemática em duplicata nem validação clínica independente.

## Critérios editoriais

O registro primário e a publicação podem conter tamanhos diferentes por coorte ou momento. Temos preferência pelo desfecho primário, população de análise explícita, controle comparável e seguimento suficiente. Dados sem controle, medidas anatômicas, sinais secundários e analogias recebem interpretação própria. O [conjunto de controles](../resultados-negativos/README.md) verifica se a classificação preserva resultados negativos. Não estimamos probabilidades de cura. Os links externos e o estado de recrutamento podem mudar após a coleta.
