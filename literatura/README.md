# Como ler o índice bibliográfico

A base [inicial](../dados/publicacoes.csv) tem 18.829 PMIDs. A [expansão](indice.csv) cobre 8.635 PMIDs, dos quais 1.295 já estavam na base. A união por PMID tem **26.169 registros**. Um artigo pode pertencer a vários temas. Os [16 filtros](consultas.tsv) recuperaram 8.627 PMIDs distintos. A [seleção dirigida](selecao.txt) registra 52 leituras, oito fora dos filtros temáticos. O campo `base_original` permite anexar apenas as 7.340 linhas novas.

Um PMID é um registro bibliográfico. Pode representar revisão, protocolo, publicação antecipada, carta, estudo animal ou artigo de acompanhamento. Há 146 registros classificados como preprints na união. Por exemplo, o [preprint](https://pubmed.ncbi.nlm.nih.gov/40671803/) e o [artigo posterior](https://pubmed.ncbi.nlm.nih.gov/41992230/) sobre STAT3 não constituem duas replicações. As 20 publicações sinalizadas como retratadas foram excluídas das análises textuais e da curadoria nova. Os indicadores podem mudar.

## Busca por símbolos e limites

Dos 26.149 registros restantes, 22.792 tinham texto de resumo no campo analisado. Procuramos símbolos HGNC em maiúsculas, com fronteiras alfanuméricas, e formas antigas ou alternativas de pelo menos quatro caracteres que não colidem com outro símbolo ou alias. Encontramos 10.770 pares gene–PMID em 7.725 documentos. Em 7.473 pares o termo apareceu apenas no resumo. Há menções para 175 dos 184 genes. [Tabela de correspondências](mencoes.csv)

A busca perde grafias como nomes de proteínas, abreviações e símbolos de camundongo com outra capitalização. Pode confundir siglas comuns com genes. Em [94 pares dentro das hipóteses](../cruzamentos/pares.csv), 70 ficaram sem menção conjunta. O par RHO e SARM1 ilustra uma falha conhecida. Um [artigo que examina ambos](https://pubmed.ncbi.nlm.nih.gov/32312889/) fala em “rhodopsin” e “rho”, de modo que só SARM1 entrou na contagem. Ausência de menção conjunta não comprova originalidade. Uma menção conjunta também não demonstra interação.

## Cobertura e direitos

Os títulos e identificadores apontam para as fontes. Os resumos utilizados para indexação ficam fora do repositório. Não houve leitura integral nem julgamento de risco de viés de todos os registros. As buscas não cobrem todas as bases e idiomas. As hipóteses são uma síntese narrativa dirigida. [Termos da NLM](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html) · [Método da base inicial](../docs/metodo.md) · [Reprodução](../validacao/README.md)
