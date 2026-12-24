# Retinose pigmentar • biblioteca de pesquisa

**Edição de 24 de dezembro de 2026** · Revisão narrativa em português, índice bibliográfico e cruzamento de dados agregados.

[Resumo de quatro páginas](Resumo.pdf) · [Painel de busca](Painel.html) · [Mecanismos](docs/mecanismos.md) · [Análise e hipótese](docs/analise.md) · [Método e fontes](docs/metodo.md)

## Qual é a conclusão?

Não há cura comprovada para todas as formas de retinose pigmentar (RP). A doença reúne condições genéticas diferentes. Em um subgrupo com mutações confirmadas nas duas cópias de **RPE65** e células retinianas viáveis suficientes, o voretigeno neparvoveque (Luxturna) melhorou a capacidade de navegar em baixa iluminação. A indicação é para a distrofia hereditária correspondente. Não se demonstrou interrupção definitiva do processo degenerativo. [Carta da Anvisa](https://www.gov.br/anvisa/pt-br/assuntos/sangue/terapias-avancadas/ensaios-clinicos-autorizados/cartas-de-aprovacao/carta-de-aprovacao-luxturna.pdf/@@download/file) · [Ensaio randomizado](https://pubmed.ncbi.nlm.nih.gov/28712537/) · [Seguimento](https://pubmed.ncbi.nlm.nih.gov/33798654/)

**Hipótese priorizada para investigação.** Enquanto houver cones funcionais, em formas iniciadas nos bastonetes, será possível diminuir a perda de visão central protegendo os cones do estresse metabólico e oxidativo além de tratar a causa primária? A evidência em animais justifica a pergunta. O benefício adicional e a segurança dessa combinação em seres humanos não foram demonstrados. [Fundamentos e critérios para refutar a hipótese](docs/analise.md)

## Como explorar

Baixe e abra **Painel.html** em um navegador com JavaScript. A busca funciona localmente. Só é preciso internet para consultar as fontes originais. Use **A+**, **A−** e **Modo escuro** para ajustar a leitura. Caso o visualizador não execute o painel, abra o arquivo baixado diretamente. Também é possível ler os textos em Markdown e as tabelas em CSV.

| Para explorar | Arquivo | Cobertura |
|---|---|---|
| O que cada estudo permite concluir | [Fichas de evidência](dados/evidencias.csv) | 38 sínteses selecionadas com limites e fontes |
| Gene e processo biológico | [Atlas](dados/atlas.csv) e [mecanismos](dados/mecanismos.csv) | 98 entradas de ORPHA 791 em 13 grupos editoriais, incluindo dois candidatos |
| Outras síndromes e funções | [Associações Orphanet](dados/genes_orphanet.csv) e [Gene Ontology](dados/funcoes_go.csv) | 151 associações, 140 símbolos e 131 registros de proteínas |
| Localizar uma publicação | [Índice PubMed](dados/publicacoes.csv) | 18.829 PMIDs distintos, com nove marcas de retratação |
| Conferir um ensaio e seus artigos | [Estudos](dados/estudos.csv) e [vínculos](dados/vinculos.csv) | 330 NCTs e 672 pares NCT–PMID |
| Auditar os resultados | [Primários](dados/desfechos_primarios.csv) e [valores por grupo](dados/valores_por_grupo.csv) | 91 desfechos primários em 41 registros com resultados depositados |
| Conferir a seleção | [Triagem de randomizados concluídos](dados/triagem_randomizados.csv) e [contagens](dados/contagens.json) | 36 registros, 28 com foco retiniano |

**Exemplo de leitura.** Consulte a ficha E18 sobre RdCVF. O [artigo ligado](https://pubmed.ncbi.nlm.nih.gov/41769936/) mediu cones em camundongos. O [ensaio PRODYGY](https://clinicaltrials.gov/study/NCT05748873) mede inicialmente segurança em pessoas. A ligação entre os dois explica a hipótese, mas ainda não demonstra melhora visual em humanos.

## Limites e privacidade

O índice não é uma revisão sistemática exaustiva nem contém todos os textos integrais. As fichas usam fontes selecionadas, principalmente resumos científicos, dados de registro e documentos oficiais. Não há dados individuais, prescrição, estimativa de prognóstico pessoal ou validação clínica da hipótese. Status de estudos mudam. O repositório não se atualiza sozinho.

Este projeto contém apenas informações públicas de pesquisa. Mantenha a cópia em local privado. Não inclua laudos, sequências pessoais, nomes ou prontuários no histórico Git. As instruções para conferir e atualizar a edição estão no [método](docs/metodo.md).
