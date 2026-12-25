# Retina Lab 2 · Relatório de verificação científica

**Resultado principal.** O laboratório executou seis campanhas de referência, tomando 148 decisões de simulação. A repetição de condições entre campanhas reduz esse número a **71 protocolos de simulação distintos**. O agente encontrou casos em que modelos rivais produzem as mesmas observações. A estratégia adaptativa de escolha dos pontos empatou com a grade fixa nos testes de energia. Os resultados descrevem o simulador e tabelas publicadas. Não identificam um tratamento nem permitem prever recuperação da visão.

[Guia de execução](README.md) · [Resultados e hashes das seis campanhas](../../manifests/campaigns/reference.json) · [Comparação com cinco sementes](../../manifests/campaigns/benchmark.json) · [Reanálises e referências](EVIDENCIAS.md)

## O que o agente investiga

O desenho varia uma única intensidade adimensional por protocolo. Existem 33 níveis igualmente espaçados, de 0 a 0,5 em A e C, e de 0 a 1 em B. Réplicas pareadas compartilham os fluxos de aleatoriedade do [motor v1](../lab/RELATORIO.md). Cada condição usa instrumentos com resolução, ruído sintético, limite de detecção e controle de qualidade. Os canais ausentes e censurados continuam identificados. A faixa empírica central de 95% entre réplicas virtuais descreve dispersão. Não estima a incerteza em uma população de pacientes.

1. Antes de cada medição, o executor grava a pergunta, a intensidade, a versão e a justificativa. O nível máximo fica reservado desde a primeira rodada. Nenhum valor desse nível entra na escolha adaptativa de pontos ou no treino dos parâmetros.
2. Após a reserva, a grade e a estratégia adaptativa observam os índices 0, 31 e 16. A grade divide o maior intervalo. A estratégia adaptativa multiplica a largura por `1 + min(1, 5 × variação)`, com a maior diferença absoluta observada entre as pontas no mesmo mecanismo e tempo. Valores ausentes não pontuam. A terceira estratégia sorteia níveis sem reposição. Uma rodada de B mede os cinco modelos com o mesmo incremento.
3. Quando há dois vizinhos já medidos fora da reserva, o agente gera um teste novo. Procura o instante de maior divergência entre manter o valor do vizinho inferior e interpolar os dois vizinhos. Compara as previsões congeladas com a medição seguinte. A diferença absoluta entre os erros deve exceder 0,021 u.a. para separá-las. A margem é uma regra computacional, sem valor de significância estatística.
4. A partir de sete rodadas, três rodadas consecutivas com todos os desafios indistinguíveis encerram a busca. Outros motivos de parada incluem esgotar o orçamento, os desenhos ou os recursos, sofrer cancelamento ou detectar divergência de identidade.
5. Em isolamento, o agente cria e avalia aproximações matemáticas dos sinais disponíveis. A [gramática e os testes](CANDIDATOS.md) restringem as estruturas permitidas. A revisão humana pode habilitar uma equação como comparador de simulações futuras. O sistema não reescreve o motor nem promove um candidato a evidência biológica.

## Campanhas de referência

Usamos semente 42, oito réplicas virtuais por cenário, cinco instantes e os orçamentos padrão. A contagem de 25.920 registros instrumentais inclui canais sem valor utilizável. A execução pode reutilizar um resultado com identidade idêntica. Cada registro de campanha preserva os motivos das decisões, inclusive quando outra política já mediu o mesmo ponto.

| Campanha | Ensaios | Perguntas com previsão | Resultado sintético |
|---|---:|---:|---|
| A · RHO | 8 | 5 | Em 7 de 8 níveis, o deslocamento de tráfego discordou do sinal. Sinal constante é uma premissa. |
| B · Energia adaptativa | 30 | 15 | Diferença máxima de ATP final entre M0–M4 de 0,30213 u.a. no incremento 1. M3 e M4 coincidiram com a mesma capacidade. |
| B · Grade fixa | 30 | 15 | Mesmos seis níveis que a estratégia adaptativa. Ambas separaram 9 previsões. |
| B · Aleatória | 30 | 15 | Separou 5 previsões. O conjunto de perguntas mudou entre desenhos. |
| C · Glia | 8 | 5 | O marcador permaneceu ambíguo em 8 de 8 níveis por construção. |
| D · Integração | 42 | 21 | Seis rodadas intercaladas de A, B e C. A comparação entre domínios mantém as restrições de espécie, unidade e observável. |

Foram 48 avaliações de candidatos, com 28 identificadores de equação e treino distintos. Nas 48 avaliações, 24 resultados foram exploratórios, 20 inconclusivos e 4 refutaram o ganho proposto. Os registros repetidos não são replicações biológicas independentes. Nenhum dos candidatos das campanhas de referência foi aprovado ou incorporado.

### Comparação de políticas

O ensaio adicional avaliou três estratégias em B com sementes 11, 17, 23, 31 e 42, oito réplicas, sete níveis e cinco mecanismos. Cada campanha teve 35 ensaios. O orçamento de um piloto era de 45. Na semente 17, a estratégia aleatória parou no ensaio 40 pelo critério de três rodadas, e a comparação automática recusou os tamanhos diferentes. Fixamos o orçamento de 35 para todas as estratégias antes de resumir o ensaio adicional. Trata-se de análise exploratória posterior ao piloto.

Comparamos a família linear sobre a mesma intensidade reservada, exigindo igualdade do hash das observações de teste em cada par de mecanismos. O resultado é o erro absoluto médio (MAE) com peso igual por mecanismo, seguido de média simples entre sementes. Menor é melhor para esse alvo.

| Estratégia | MAE médio na reserva, u.a. | Observação |
|---|---:|---|
| Grade fixa | 0,013366 | Mesmos índices nas cinco sementes |
| Adaptativa | 0,013366 | Escolheu exatamente os índices da grade nessas campanhas |
| Aleatória | 0,010264 | Menor erro em quatro das cinco sementes |

A posição do teste no extremo favorece certas distribuições de pontos de treino. Cinco sementes, uma intensidade reservada e um único tipo de aproximação não fundamentam superioridade geral. M3 e M4 coincidem e entram separadamente na média descritiva dos cinco mecanismos. A contagem de desafios separados depende das perguntas formuladas e não mede a precisão na reserva. A estratégia adaptativa continua experimental. O [ranking de lacunas da v1](../../retina_lab/analysis/planner.py) permanece disponível.

## Onde a evidência limita a Matrix

- **RHO.** Em Scott, 9 de 23 trocas com tráfego alto apresentaram sinal baixo. O erro de M3 foi 0,44945 contra 0,26860 da média na transferência de sinal. Os controles WT e vetor em levedura não calibram a superfície em células humanas. [Auditoria dos instrumentos](INSTRUMENTOS.md).
- **Energia.** Em Feng, antecipar ATP pela razão de NAD+ deu erro de 0,73772 contra 0,48774 da constante. Em quatro condições de explante o ATP tecidual também perdeu para a razão constante ao antecipar Arr3. A omissão de uma condição pode inverter a comparação. Esses resultados limitam a interpretação do gráfico de ATP.
- **Glia e função.** As mudanças de marcadores publicadas não resolvem a distinção entre preservação, destino celular e integração funcional. Na missão D não há acoplamento causal validado entre os três sistemas. [Análises e unidades](EVIDENCIAS.md).
- **EPR.** As medianas regionais de IDUA provêm de quatro doadores saudáveis. Ao aumentar o critério de cobertura, restam três pares e a direção do contraste muda. Os dois números são estáticos e a geometria é esquemática. [Leitura da Matrix](MATRIX.md).

F1 identifica um cenário sintético e F2 identifica a reanálise retrospectiva de medições previamente publicadas. Previsão prospectiva em uma amostra externa independente, eletrofisiologia calibrada e projeções clínicas permanecem bloqueadas. Uma referência bibliográfica sugerida pelo agente ainda requer leitura e avaliação de qualidade.

## Verificações e próximos passos

| Etapa | Estado | Evidência |
|---|---|---|
| G0–G1 · Base, identidade, fila e retomada | PASS | Código anterior preservado. [Interrupção do executor](../../tests/campaigns/restart.py) após três ensaios de B, retomada e recomputação dos 30 ensaios com o mesmo hash |
| G2–G3 · Instrumentos e medição | PASS | Sete instrumentos sintéticos, três leitores de arquivos e dez contratos bloqueados. [Testes dos controles](../../tests/campaigns/test_instruments.py) |
| G4 · Separação treino e reserva, erros e abstenção | PASS | [Testes dos candidatos](../../tests/campaigns/test_candidates.py) e [da seleção adaptativa](../../tests/campaigns/test_runner.py) |
| G4 · Validação preditiva biológica | BLOCKED | Faltam controles compatíveis e observações externas independentes para os alvos pretendidos |
| G5–G6 · Missões e interface | PASS | [Chromium](../../tests/campaigns/browser.py) em 1440 px com WebGL 2 e em 390 px com Canvas 2D. Sem ensaio em iPhone físico |
| G7 · Reprodução | PASS | Cópia limpa em Linux x86_64, glibc 2.41, CPython 3.12.14, ambiente virtual sem pacotes adicionais para os testes numéricos. Hash de B adaptativa `a361a9df05a858ea078c6c03bfc28039f93136bac763fc34482a44acd58e8737` |
| G8 · Revisão técnica separada | PASS | Revisão por outro agente. Corrigimos a adoção entre versões, a comparação de planos diferentes, a pausa durante a síntese e a remoção de campos do ZIP. [Regressões](../../tests/campaigns/test_regressions.py). A revisão científica humana permanece pendente |

**Prioridades de pesquisa** conforme a lacuna e a viabilidade atual.

1. Conferir o Dataset S02 final de Chen quando autorizado e disponível, antes de testar Light nas posições reservadas. Preservar o resultado negativo de Scott.
2. Procurar séries de ATP, redox e função medidas na mesma unidade biológica e avaliar modelos com conjuntos externos reservados. Sem essa informação, prosseguir apenas com testes de sensibilidade e precisão numérica.
3. Buscar observações conjuntas de destino glial, sobrevivência e função para distinguir explicações rivais. Manter os resultados de marcador em separado.
4. Exigir autorização e separação por pessoa para qualquer extensão longitudinal de USH2A. Reavaliar IDUA por cobertura em material independente antes de modelar uma distribuição espacial.

Para reproduzir os testes e explorar resultados, consulte o [guia](README.md). Os serviços contínuos e a restauração foram verificados localmente. A ativação em um servidor dedicado e o TLS do domínio dependem da instalação de destino.
