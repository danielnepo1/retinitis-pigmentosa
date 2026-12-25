# Dados que faltam e limites de uso

## Sinalização de RHO · BLOQUEADO

[Chen et al., PMID 42961938](https://doi.org/10.1073/pnas.2624087123) é o artigo PNAS de 3/11/2026. O [preprint](https://doi.org/10.64898/2026.07.27.740619) de Chen, Liu e Chang explicita a ligação com o [BioProjeto PRJEB100940](https://www.ebi.ac.uk/ena/browser/view/PRJEB100940) e o [código dos autores](https://github.com/jingliu-ut/SynLib_NextSeq_DMS_Analysis/tree/75f4cb68f021a6a80eaab2cb59c959a8114fb17c). Trata-se de uma única linha experimental. A proteína é humana, em levedura, região EL2–TM6. Há repórteres de atividade em escuro e luz e de abundância celular total, diferente de expressão de superfície em HEK293T. Reamostrar leituras 30 vezes não cria réplicas biológicas.

* A seção de métodos do preprint remete ao Dataset S2 e descreve escores finais escalados por paradas e sinônimas. A tentativa de suplemento na PNAS retornou HTTP 403. PMC13732077 indicava embargo até **30/04/2027**. Europe PMC não forneceu suplemento utilizável. DataCite e Figshare por DOI não localizaram cópia confirmada. Isso descreve os acessos desta execução, sem concluir que a tabela inexiste.
* Na revisão GitHub indicada, o notebook exige dark_df.csv, light_df.csv e ymScarlet_df.csv ausentes na árvore. Depois de congelar o protocolo, inspecionamos a prévia truncada de uma tabela de 2.121 linhas. As linhas exibidas cobriam só duas posições e incluíam transformações do notebook. A prévia não foi usada para ajustar modelos. Não se recuperaram escores por imagem.
* A consulta ENA de run_accession e fastq_bytes somou 50.995.391.719 bytes em 25 corridas. Somente metadados foram lidos. Os arquivos brutos não equivalem à tabela harmonizada. A reconstrução exigiria também parâmetros dos experimentos, verificação de custos e um piloto separado.
* [Scott et al., PMID 38324225](https://doi.org/10.1007/s00239-024-10154-3) mediram ativação de RHO humana em levedura com outra biblioteca. Compartilham autor e sistema com Chen. O resumo não fornece a matriz. Página do editor indisponível nesta execução (503), sem cópia aberta confirmada nas consultas a Europe PMC, OpenAlex ou Figshare. Não se presume independência nem licença de redistribuição.

Priorizar o S2 final com referência da sequência, identificadores, controles e versão de escala. Antes de abrir valores, validar o dicionário, chave da troca, filtros, condição e se Light é o escore definido no protocolo. Se forem diferentes, versionar e justificar a mudança. Preservar a indisponibilidade atual no relatório.

## Demais eixos

* **RUSH2A · BLOQUEADO POR ACESSO.** [Inventário, política e minuta em inglês](RUSH2A_ACESSO.md). Não foram enviados pedidos ou mensagens, aceitos acordos ou declarada aprovação. Dicionário, grade oficial, elegibilidade do solicitante e local de processamento autorizado continuam pendentes. Nenhum dado individual deve ir ao Git.
* **RPGR · análise parcial.** Metadados e direitos de versão conferidos. O objeto RDS tem 1,48 GB, sem piloto em subconjunto menor nesta sessão. A prioridade é uma matriz anotada compacta com identificação da unidade biológica. Os atlas saudáveis foram reutilizados em agregados. Uma coluna de PRPF31 bulk continua sem vínculo GSM inequívoco. Não usá-la como réplica independente.
* **H01.** Não foi localizado um painel diretamente comparável de substratos, redox, energia e função no mesmo sistema. Nenhuma calibração biológica foi realizada.
* **H08–H10.** Fontes e níveis de leitura na [matriz](../../resultados/fase4/recuperacao/matriz.csv). Em especial, para PMIDs 38065067 e 42842903, a extração ficou limitada aos resumos. Não há atestado de eficácia ou segurança.
