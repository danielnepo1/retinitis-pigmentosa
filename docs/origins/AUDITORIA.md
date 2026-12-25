# Auditoria de Retina Origins

**25 de dezembro de 2026, UTC.** Os identificadores abaixo se referem às revisões efetivamente examinadas. O registro da auditoria é posterior às corridas.

- **B** = `6b3f94ef48d62f6d7746a49dea36121e54333ad5`, main e HEAD remoto, merge do PR #7 sobre o #6.
- **C** = `cbd57f5001061dcf41c8b9450b4448bd10935945`, regras, perguntas e contrato do controle antes da corrida. Literatura, derivados históricos e partes dos dados já vistos. Sem alegação de pré-registro externo.
- **R** = `bd6c3784eef3830c3cf47ab554cd8bb307aa75e0`, código e resultados conferidos, com registro das correções científicas.
- **T** = `3a46176e58827ad548b9a3c452f5ce530388f749`, correções da revisão técnica e teste de regressão. O único acréscimo posterior é esta auditoria.

## Estado e autorização

O workspace não tinha checkout inicial. Clonamos do endereço indicado, com árvore limpa. Consultamos o conector GitHub, `git ls-remote`, `git status -sb`, `git branch -r --no-merged main` e histórico. Nove branches incluindo main, nenhuma branch remota com commits não integrados, PRs #1–7 fechados, sem PR aberto. Além de main estavam disponíveis cursor/licenca-nao-comercial-6913, fase4/validacao-independente, fase5/continuidade-mecanismos, fase5/validacao-funcional, lab/matrix-v3, lab/matrix-v4-cientista, lab/retina-autonomous-v2 e lab/retina-engine-v1. As referências permaneceram iguais na reconferência. Isso não revela trabalho local de terceiros.

Não havia AGENTS.md nem guia de contribuição dedicado no checkout. Lemos README, LICENSE, LICENSE-DOCS, NOTICE, CITATION.cff, documentação da Matrix, do Lab e das fases anteriores. O conector e o README indicam **público**, em conflito com a descrição de repositório privado. A entrega foi preparada na branch local `lab/retina-origins`, sem tornar a contribuição pública, alterar permissões ou efetuar merge.

## Gates

| Gate | Estado | SHA | Comando ou conferência e evidência |
|---|---|---|---|
| G0 | PASS | B, R, T | `git ls-remote origin HEAD 'refs/heads/*'`, busca de PRs e `git diff --name-only 6b3f94e..3a46176`. Anteriores intactos. A nova edição do inventário altera somente os quatro hashes de código/interface modificados e acrescenta os itens de Origins. |
| G1 | PASS | B, R, T | Comandos abaixo. Lab, Matrix, Matrix estrita, 256 testes históricos sem omissão e sete hashes numéricos reproduzidos nas três revisões. |
| G2 | PASS | R, T | `python3 -m retina_origins registry` e testes Records. 16 perguntas, 16 arestas em nove compartimentos, 62 registros de fontes identificáveis. |
| G3 | PASS | C, R, T | `git show cbd57f5:docs/origins/PROTOCOLOS.md` e `python3 -m retina_origins panel`. Cinco protocolos com três rivais, previsões e decisão. |
| G4 | PASS | R, T | No escopo F2 e F1, `python3 -m retina_origins verify`, conferência dos oito hashes externos, extração XLSX, dupla conferência de S2 e testes de perturbação, agrupamento e exposição de arquivos. Limites de independência documentados abaixo. Nenhuma validação externa concedida. |
| G5 | PASS | R, T | `python3 -m retina_origins run`. Média e ridge com validação agrupada, comparações WT e entre braços, balanços de posto deficiente e teste de inclusão pelas marginais. A separação causal permanece indeterminada. |
| G6 | PASS | B, R, T | `git diff --exit-code 6b3f94e..3a46176 -- resultados docs/fase4 docs/fase5 manifests/matrix/studies` e testes Measurements. Transferências negativas e bloqueio de Chen preservados. |
| G7 | PASS | R, T | `python3 -m retina_origins verify`, `cmp`, cinco auditorias do Cientista, 21 testes novos em T e `git diff --check 6b3f94e..3a46176`. Reexecução em ambiente virtual limpo e `python3 -m pip check` sem conflito. |
| G8 | PASS | C, R, T | Revisão adversarial por agente independente sobre a árvore em construção após C, correções em R, nova leitura técnica de R, correções em T e reexecução das verificações. Parecer e limites abaixo. |

**Fora do escopo de aprovação de G4.** Independência biológica entre artigos, lotes ou tempos sem identificadores permanece desconhecida. Confirmação F3/F4 está BLOCKED. A [custódia](../matrix/VALIDACAO.md) exige reserva real, compromisso anterior, pessoas e contas distintas para as decisões. Não há tal reserva aqui. Os revisores computacionais não fornecem aprovação clínica ou ética.

## Execução e fontes externas

A primeira passagem sem fontes reproduziu Lab e Matrix normal, com quatro recálculos. O modo estrito sem arquivos saiu com código 2 e seis testes de Matrix foram omitidos. O [catálogo](../matrix/CATALOGO.md) identificou OCT5k CC0, a edição antiga dos dados de Rasti e o exemplo Celeris da ERGAssist. Foram obtidos para conferência local pelo caminho público dos autores e pelo caderno da edição, sem redistribuição. A página de Rasti disponibiliza o material e pede a referência a [Rasti et al.](https://doi.org/10.1109/TMI.2017.2780115). A licença específica de redistribuição dos TIFFs e do exemplo animal não foi presumida. O inventário de [OCT](../matrix/OCT.md) e [ERG](../matrix/ERG.md) dá URLs e SHA-256. Conferimos ZIP, RAR, os 530 TIFFs na ordem definida e PRAC1. Nenhuma imagem, caminho individual, credencial ou chave de identificação foi acrescentada.

Definir OCT5K_ZIP, RASTI_ROOT e ERG_FILE fora do Git conforme o [guia da Matrix](../matrix/README.md). No ambiente da [reprodução](REPRODUZIR.md), executar na raiz em Bash.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -m retina_lab verify
python3 -m retina_matrix verify
python3 -m retina_matrix verify --require-all --oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE"
for suite in lab campaigns matrix fase4 fase5 fase5_ext origins
do
  python3 -m unittest discover -s "tests/$suite" -v || exit 1
done
for id in rho-janela glia-cruzada energia-pulso estrutura-deriva
do
  python3 -m retina_matrix scientist audit "$id" --published || exit 1
done
python3 -m retina_origins verify
node --check retina_matrix/web/app.js
git diff --check 6b3f94e..3a46176
~~~

| Suíte | B com fontes | R com fontes | T com fontes |
|---|---|---| --- |
| Lab | 31 | 31 | 31 |
| Campanhas | 35 | 35 | 35 |
| Matrix | 100 | 100 | 100 |
| Fase 4 | 33 | 33 | 33 |
| Fase 5 | 24 | 24 | 24 |
| Extensão | 33 | 33 | 33 |
| Origins | NA | 20 | 21 |
| Total aprovado | 256 | 276 | 277 |

As respostas completas de `verify --require-all` em B, R e T tiveram SHA-256 idêntico, `45b707f18a9c4bd307e1df14b72e66ddbaa4c8efa001e0543c67dc346190138b`, com `skipped=[]`. A tolerância do Lab foi mantida em 1e−10. Conferimos `#origens` em Chromium headless com Playwright nas larguras 320, 390, 1024, 1280 e 1440 px. Cinco fichas, quinze hipóteses, links PubMed, troca com `#cientista`, largura do documento igual à da tela e nenhum erro JavaScript observado. A rota respeita o mecanismo de autorização configurado na Matrix e confere o hash antes de servir o resumo.

## Escopo bibliográfico

Busca dirigida, sem estimativa de exaustividade. Os [62 registros](../../manifests/origins/fontes.csv) incluem estudos de contexto, comentários, uma correção e versões que não contam como replicações. Foram consultados os 21 pontos de partida e procurados negativos, em especial com F45L, V209M, F220C, oligomerização, tráfego, renovação, cone, lactato, CNG e PARP. A busca recente de RHO foi uma triagem por relevância. Consultamos os vínculos CommentsCorrections nos XML PubMed por PMID. O par ErratumIn/ErratumFor ligou 37656622 a 39709606, levado em conta na [ficha P3/P5](CONES_TRANSICAO.md). Ausência de vínculo indexado não exclui correção. Os detalhes de versão e os limites estão também nas fichas de [estrutura](ESTRUTURA.md) e [fontes complementares](FONTES_COMPLEMENTARES.md). Não houve compra nem pedido a terceiros.

- A URL convencional de S02 da [publicação de Chen](https://pubmed.ncbi.nlm.nih.gov/42961938/) retornou HTTP 403 e a tentativa de XML no acervo aberto PMC retornou 404. Os dois códigos não provam que o arquivo não existe. Não há leitura de Light, Dark ou abundância dessa tabela. O [contrato antigo](../fase4/PROTOCOLOS/RHO.md) segue intacto.
- Para [Dryad gxd25482w](https://doi.org/10.5061/dryad.gxd25482w) obtivemos metadados e inventário v463784, avanço sobre a limitação anterior. O download do README 4960375 retornou HTTP 403. Nenhuma série individual do depósito foi incorporada. Os dados de Caruso não completam a série ATP/NAD.
- Para P1 foram conferidos Scott S2, Manian e os hashes dos dois PDF S1 de McKee e Roushar e da cópia tabular. O recálculo de superfície usa o contrato da Matrix, sem nova extração integral dos dois PDFs. A tabela suplementar de Scott e as figuras acessíveis foram confrontadas com estudos de membrana e resposta em bastonetes. O resumo de um artigo e o próprio suplemento não são dois laboratórios.

## Organização e revisão independente

A seleção de modelo e intensidade foi possível. Não havia preço por tarefa para demonstrar custo mínimo. N0 usou comandos, hashes, planilhas e testes. Para N1 de metadados foi usado gpt-6-luna em intensidade baixa. Para N2 de interface e QA técnico foi usado gpt-6.2-sol em média. Para N3 de estrutura, fisiologia e revisão adversarial separada foi usado gpt-6.2-astra em alta. A coordenação integrou metabolismo, RHO, estatística e implementação. Não foi necessário N4 adicional.

A revisão N3, sem autoria das análises, conferiu as 34 linhas de Scott e usou mínimos quadrados em matriz aumentada para conferir a ridge. Recontou as colunas dos XLSX, recalculou seis contrastes elétricos, três de ONL e doze diferenças isotópicas. Comparou 90 valores do TIFF com o CSV. Recalculou os postos por decomposição em valores singulares e o contraste glial por animal e lote fora do analisador. Os valores centrais conferiram. A revisão mudou a interpretação em pontos específicos.

1. A descrição do veículo em Caruso e o uso de STDV versus EPM precisavam ser explícitos. Registramos o conflito e mantivemos a sensibilidade na escala da planilha. Os IC adicionais de Bonferroni restringem a conclusão sobre as três idades.
2. A diferença de 0,01 ponto em dois cenários cabe no arredondamento. Acrescentamos um diagnóstico posterior de ±0,030 ponto sem retirar os valores iniciais. A marcação de caspase sugere vias diferentes, sem estabelecer executores exclusivos.
3. A dupla marcação de [Sahaboglu](https://pubmed.ncbi.nlm.nih.gov/23392176/) fornece uma contraprova direta à interpretação da coincidência dos picos. E15 agora identifica o caráter indireto do estímulo bipolar.
4. Separamos o campo `manipulation_passed` do veredicto primário. O verificador exige QC, manipulação, replay e o veredicto arquivado. A dinâmica de estrutura e viabilidade é imposta. Um único controle sob o nulo não estima poder.

A revisão técnica N2 confirmou os números em R e apontou que remover a relação E01 passava na exportação isolada do registro. Em T a exportação exige o conjunto de IDs E01–E16 e há um teste de regressão. Foram incluídas na conferência de integridade as três fichas de apoio e o guia de reprodução, totalizando oito documentos de Origins. O link então pendente aponta para a presente auditoria, posterior ao inventário. Em T, repetimos as seis suítes, os 21 testes de Origins, o extrator, a conferência do painel e os cinco replays. As saídas de `python3 -m retina_origins run` com uma thread e com `OPENBLAS_NUM_THREADS=2 PYTHONHASHSEED=29` foram idênticas ao JSON arquivado por `cmp`. Os 21 testes também passaram no ambiente isolado da reprodução.

O PR não foi enviado. A revisão aqui registrada é independente da implementação quanto à autoria dos agentes, sem equivalência a revisão externa de laboratório, revisão clínica ou decisão humana de promoção.
