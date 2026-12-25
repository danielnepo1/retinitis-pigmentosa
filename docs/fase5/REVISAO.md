# Revisão adversarial e registro da execução

**24/12/2026 UTC.** O ponto de partida é o [PR anterior](https://github.com/danielnepo1/retinose-pigmentar/pull/1). A consulta a refs, PRs e tarefas abertas identificou a principal `main` em `23294062f00d866585d77c7fdd13ec27471844ac` e `fase4/validacao-independente` em `7d17379eb8b0e39ea34db42ad236c0f2815e3b6f`, sem linha concorrente da Fase 5. A branch `fase5/validacao-funcional` descende desta última. Não havia AGENTS.md aplicável. A equipe conferiu as instruções disponíveis, os CSV de estado, hipóteses e fontes, o relatório, os cinco eixos, a reprodução, as ressalvas, a revisão e os protocolos da Fase 4 antes das respectivas análises. A extensão de IDUA permanece separada do denominador de 96 genes.

## Distribuição de trabalho

Os níveis abaixo indicam complexidade e risco de interpretação. Os perfis de agentes correspondem à seleção exposta pelo orquestrador. No processo principal não houve troca dinâmica de modelo. O trabalho de N0/N1 usou scripts e consulta direta. Não houve contratação, aquisição ou API paga acionada pela equipe. A medição de custos internos de inferência não está disponível.

| ID e nível | Entrada e dependência | Responsável e saída | Critério de aceite |
|---|---|---|---|
| 5A · N0–N2 | Refs, PR, documentação e hashes da Fase 4 | Coordenação, ESTADO_FINAL e catálogos | Rastrear os 31 itens anteriores e os bloqueios |
| 5B · N3 | 5A, S1 dos três ensaios e referência P08100 | Coordenação, rho.py e RHO.md | Posições disjuntas, comparadores e regra de decisão aplicada |
| 5C · N3 | 5A, modelos M0–M4, Dryad e figuras | energia5, metab*.py e METABOLISMO.md | Braços de teste reservados e unidades distintas |
| 5D · N3 | 5A, Lin, Yu e atlas saudáveis | Coordenação, idua.py e IDUA.md | Verificar alelos, controles e pares por doador |
| 5E e 5F · N3 | 5A, Lee, Li e matrizes anteriores | glia5, glia_*.py e GLIA_RNA.md | Conferir totais por biblioteca, anotação e composição |
| 5G e 5H · N2–N3 | 5A, termos JAEB, estudos e registros | clinica5, CLINICA.md, minuta e matriz | Nenhum contato, um programa PIONEER e domínios separados |
| V · N4 | Saídas e protocolos 5B–H | adversarial, auditoria.py e objeções abaixo | Recalcular estimativas críticas e localizar fontes de erro |
| S · N3–N4 | V, testes e relatórios | Coordenação, painel, PDF, síntese e verificação | Reexecução em ambiente separado e conclusões limitadas |

Coordenação e agentes de metabolismo e RNA usaram o perfil avançado disponível (`gpt-6.3-astra`, herdado nos agentes, esforço da sessão principal não informado). Para acesso e revisão clínica foi selecionado `gpt-6.2-sol` com esforço alto. Para revisão adversarial, `gpt-6.3-astra` com esforço extra-alto. O revisor foi outro agente computacional. Uma avaliação metodológica humana externa segue pendente.

## O que foi fixado antes dos cálculos

A série de protocolos versionados inicia em `dec733c` para clínica, `537076f` para RHO e IDUA, `7d97efb` para metabolismo, `a466663` para glia e RNA e `2265e27` para a leitura de transducina. A ampliação exploratória `34409cd` sobre Xue veio após os dois primeiros testes metabólicos e antes da leitura das respectivas barras. Essas especificações são locais, com histórico de exposição aos resultados publicados, dados e exemplos anteriores. O estudo é retrospectivo. Não houve registro público prospectivo cego. Novas condições exigem emenda datada e classificação exploratória.

## Tentativas de invalidar as conclusões

| Objeção | Verificação e efeito na decisão |
|---|---|
| Posições repetidas ou vazamento entre treino e teste de RHO | O revisor leu tabelas originais, verificou a sequência e retirou todas as posições do painel de treino. Refez os ajustes com outra implementação. As 74 posições externas são disjuntas. A equipe compartilhada entre publicações limita a independência. |
| O ganho pode vir de subtrair o próprio veículo | A sensibilidade pré-especificada com apenas MEE mudou o resultado interno. No externo o intervalo continuou contendo zero. O desfecho secundário de temperatura não resgata a decisão primária. |
| O sinal de erro muda quando se troca de painel | Razão abaixo de um em 549/653 contra 4/102. O modelo ampliado antecipou 67 quedas externas. A inversão do ganho no segmento 5 envolve só uma posição. Resultados diagnósticos posteriores, sem retreino corretivo. |
| Mapeamento de identidade pode produzir comparações falsas | L131P da tabela não foi unida a S131P da figura. A atividade de Pro533Arg não foi atribuída a Pro533Gln. A construção de Arg100Gly e o RNA sanguíneo têm denominadores diferentes. |
| Expressão preferencial de IDUA poderia depender do filtro | Em Yan, a mediana de bastonetes passa de 0 a +0,082 com 50 células. Depleção e enriquecimento por classe, detecção rara e contaminação são explicações alternativas. ARR3 também apareceu em bastonetes. |
| Anotação circular e pseudorreplicação | Pouca interseção de rótulos Müller em RPGR. Na glia de Lee, selecionar por marcadores de suporte pode perder estados reprogramados. Linhas de planilha de acuidade não correspondem necessariamente a animais. A duração não pode ser inferida de uma linha por tempo. |
| Ajustes metabólicos podem ser triviais | Em Xue, qualquer constante entre os dois alvos dá o mesmo MAE mínimo. Em Feng há coincidências exatas entre braços RDY. Os ensaios de NAD+ e ATP não podem ser pareados por linha. Leitura de pixels quantifica incerteza gráfica. |
| Evidência humana duplicada ou além do observado | O caso de 2021 integra o PIONEER. A definição retrospectiva do limiar no resumo primário prevalece sobre comunicação institucional conflitante. Intensidade grave não permite inferir a classificação regulatória do evento. Persistência anatômica do enxerto não demonstra transmissão. |

O [verificador independente](../../scripts/fase5/auditoria.py) não importa o código analítico do projeto. Compara 4.350 linhas de predições, 30 pares MAE/RMSE, dez contrastes de ganho, reamostragens externas e, a partir dos H5AD, 480 resumos de classe e 96 contrastes, com tolerância absoluta de 5,1 × 10⁻¹⁰ nos campos arredondados. [Registro de execução](../../manifests/fase5/logs/reexecucao.txt). Não recalculou independentemente Spearman, a figura de transducina nem todos os demais eixos. Para estes houve revisão documental, de código e de consistência, complementada pela reexecução dos programas originais.

O verificador histórico da Fase 2 detectou sete referências que faltavam no catálogo de 26.169 publicações. Foram identificadas por DOI e PMID no [catálogo da Fase 5](FONTES.csv) e nas citações. A checagem adicional confere a correspondência das sete identificações. A base bibliográfica histórica e os critérios do verificador foram preservados. Os testes de navegação foram ampliados para cobrir o conteúdo novo.
