# Fase 5 · Da expressão de superfície à função visual

> **[Ler a continuidade da Fase 5](continuidade/RELATORIO_FINAL.md)** com os novos ensaios de sinalização, medições metabólicas, análises de RNA e auditoria clínica. [Painel atualizado](../../Painel-fase5.html) · [Resumo executivo](../../relatorios/Fase5-continuidade.pdf) · [Inventário consolidado](continuidade/ESTADO_FINAL.csv). Abaixo está o relatório da primeira edição.

**24 de dezembro de 2026** · [Resumo executivo em PDF](../../relatorios/Fase5-resumo.pdf) · [Painel offline](../../Painel.html) · [Dados derivados](../../resultados/fase5/) · [Reproduzir](REPRODUZIR.md) · [Revisão adversarial](REVISAO.md)

**Decisão principal.** Obter a tabela final de sinalização de Chen é o próximo passo com maior capacidade de mudar a interpretação dos dados de rodopsina. Na comparação executável entre dois ensaios de superfície, a resposta a YC-001 não demonstrou ganho de previsão em posições novas. Uma leitura funcional complementar encontrou uma substituição mapeável para a qual velocidade e amplitude de ativação contam histórias diferentes. Ainda falta saber se a proteína que chega à superfície responde adequadamente à luz em uma grande série de variantes.

Também foi possível resolver o acesso à matriz RPGR, reanalisar os dados de PROX1, confrontar modelos metabólicos com condições experimentais reservadas e acrescentar IDUA ao atlas em uma extensão curada. **Nenhum resultado demonstra cura, eficácia de uma combinação, autonomia visual recuperada ou segurança de uma intervenção.**

## O que mudou desde a Fase 4

[Inventário de 53 itens](ESTADO_FINAL.csv) · [Fontes e versões](FONTES.csv) · [Protocolos](PROTOCOLOS/) · [Resultados negativos](RESULTADOS_NEGATIVOS.md) · [Pendências e minutas](PENDENCIAS_ACESSO.md)

| Eixo | Evidência anterior | O que foi executado e o que se pode concluir |
|---|---|---|
| 5A · Histórico | 96 genes, 73 estritos, 480 pares e ausência de periodicidade robusta | Conferimos a base, os 78 arquivos congelados e os 31 estados anteriores. As cinco combinações seguem sem teste biológico. A extensão de IDUA não altera os denominadores. |
| [5B · RHO](RHO.md) | Separar escore de posição e troca deu MAE 0,1096 contra 0,1081. O modelo anterior por segmento falhou, 1,465 contra 0,197. | Em 653 trocas de McKee, o ganho interno estimado ao acrescentar a resposta a YC-001 foi incerto. Teste em 102 trocas e 74 posições de Roushar sem sobreposição. O MAE passou de 0,3998 para 0,4213. A tabela de sinalização e a matriz específica de OCT-980 continuam indisponíveis. |
| [5C · Energia](METABOLISMO.md) | M0–M4 dependiam de premissas sem validação experimental conjunta. | Reutilizamos os cinco modelos e três fontes experimentais sem juntar unidades. A referência da mesma classe errou menos que a mistura de classes em P23H. Proporcionalidade direta NAD+–ATP falhou em RCS. Em cones rd1, a direção do contraste dependeu do meio. H01 continua parcialmente testada. |
| [5D · IDUA](IDUA.md) | Gene ausente do atlas. | Extensão de associação clínica, matriz de 12 alelos da série e dois comparadores. Processamos 105.073 células de dois atlas saudáveis. Não se sustentou a preferência geral de expressão de IDUA nos dois tipos de fotorreceptor. |
| [5E · PROX1](GLIA_RNA.md) | H08 apoiada em modelos animais, com duração incerta. | Nove matrizes de Lee e planilha de acuidade. Contraste de ciclo de −0,354 ponto percentual na linhagem SMART e +3,321 na glia putativa 10x. Apenas 4/5.187 colunas SMART positivas. Métodos e intervenções diferem. O estado permissivo permanece hipótese. |
| [5F · RPGR](GLIA_RNA.md) | PRPF31 exploratório, 20 colunas RDH12 repetidas e acesso RPGR pendente. | Resolvemos o RDS v5 de Li. Restaram 65.101 células em oito bibliotecas de duas linhagens não isogênicas. Confirmamos 533 registros PRPF31 e mantivemos a deduplicação RDH12. A uniformidade de CLRN1 e STAT3 voltou a falhar no escopo descritivo. |
| [5G · USH2A](CLINICA.md) | Prognóstico aos 48 meses aguardava dados. | Formulário e governança JAEB inalterados em conteúdo relevante. Dez testes de contrato sintético na suíte anterior. Minuta mínima revista. **Bloqueado por acesso.** Zero participantes analisados. |
| [5H · Recuperação](CLINICA.md) | Oito estudos da revisão inicial com acesso parcial. | [Onze domínios](../../resultados/fase5/clinica/matriz.csv) com texto e suplementos acessíveis de transplante, PROX1 e caso de 2021. PIONEER 2026 avaliado pelo resumo, registro e documentação acessível. Não há teste comparativo de eficácia entre estratégias. |

O inventário conta tarefas e perguntas. Nove foram concluídas, oito parcialmente concluídas, sete refutadas no escopo testado, treze ficaram inconclusivas, oito bloqueadas por dados e oito sem teste. Isso inclui resultados históricos e verificações técnicas. Não é uma taxa de sucesso ou uma contagem de mecanismos independentes.

## Quatro conclusões que afetam o próximo teste

### 1. Uma ordenação melhor pode coexistir com previsões piores

O novo desfecho de RHO foi o log₂ da razão de intensidade com e sem 9-cis-retinal. A previsão usa os dois basais de Manian e, no modelo ampliado, a resposta a YC-001. No painel externo a correlação de Spearman subiu de 0,686 para 0,730, enquanto a redução do erro absoluto médio foi **−0,02148**, IC nominal de 95% por posição de **−0,04586 a +0,00202**. Com reajuste do treino a cada reamostragem, o intervalo foi de −0,07067 a +0,00481. O ganho interno também foi inconclusivo. Os conjuntos de treino e teste externo têm posições distintas. Há pesquisadores e tipo de ensaio compartilhados entre os estudos. A fração de quedas observadas mudou de 549/653 para 4/102. Um ganho pequeno continua possível.

![Desempenho e dispersão no ensaio externo](../../resultados/fase5/rho/transferencia.png)

Em R135G, a constante de ativação da transducina foi 4,4 frente a 3,5 × 10⁻³ s⁻¹ na referência, com amplitude parcial. Só uma missense foi mapeável nesse recorte funcional. P23H já mostrara dissociação entre tráfego e degeneração em um modelo animal. Esses casos justificam medir função diretamente. Não estimam a prevalência da discordância. As designações regulatórias de OCT-980 e o estudo NCT07408232 de segurança e tolerabilidade não resolvem essa questão.

### 2. O sistema experimental muda a previsão de energia

Em cortes de camundongo sob aglicemia, a redução estimada da inclinação do repórter de ATP com lactato foi de 49,7% em bastonetes WT, 99,0% em neurônios internos WT e 32,5% em bastonetes P23H retidos. A regra da mesma classe errou 17,2 pontos percentuais, a mistura 41,9 e a ausência de resposta 32,5. Uma condição agregada foi retida e os fundos genéticos diferem. As médias vêm de gráficos, com sensibilidade à leitura.

Em ratos RCS, a razão de médias de NAD+ foi 2,225 e a de ATP 1,488. M2 teve o menor erro dos modelos mecanísticos, 0,188, ainda acima do erro de 0,172 da referência RDY. Houve coincidência de valores entre braços de controle. As linhas de NAD+ e ATP não identificam pares de animais. Em cones rd1, a razão aproximada de PercevalHR entre Txnip e controle foi 0,633 em glicose e 1,230 em lactato. A condição com perturbação de Ldhb é compatível com dependência de utilização do lactato. É uma releitura exploratória de Xue, sem medição direta de fluxo ou recuperação visual.

![Comparação de previsões metabólicas por domínio](../../resultados/fase5/metabolismo/testes.png)

### 3. A abundância de um marcador pode esconder a etapa limitante

Em IDUA, Lin descreveu 14 pessoas de 12 famílias. Sete **das nove avaliadas sistemicamente em profundidade** não apresentavam sinais de MPS I na última avaliação. A atividade específica de Arg100Gly em construção codificante foi 133,36% da referência e cerca de 1,3% das leituras alélicas no ensaio sanguíneo tinham processamento canônico. O primeiro valor reaproveita Yu. A observação no sangue não identifica a fração retiniana. Nos dois atlas independentes do estudo clínico, as medianas relativas de RNA de IDUA em bastonetes frente a bipolares foram −0,117 e zero em log₂. Em cones foram positivas, mas em Yan só três de seis pares superaram a referência. Há pouca detecção e o epitélio pigmentar não foi amostrado. A vulnerabilidade lisossomal seletiva continua sem explicação.

Em RPGR, CLRN1 em glia de Müller passou de +1,396 em D150 para −3,045 em D200 na escala log₂. A segunda anotação repetiu a inversão nas mesmas bibliotecas. Só 6/387 das células afetadas rotuladas por algum método em D150 coincidiram. Para STAT3 em D200, a diferença global de +3,794 CPM resulta de +10,544 da composição de UMI, −6,701 do componente intraclasse e −0,049 de cobertura. A decomposição é descritiva. A mudança no RNA de LDHA também depende de estágio e contexto. Esses dados não medem fluxo metabólico.

![Estágio e composição de RNA em RPGR](../../resultados/fase5/glia/rpgr.png)

### 4. A evidência de recuperação depende da tarefa e da duração

Na glia de Lee, ciclo e marcadores de progenitor divergiram. PROX1 pode chegar à glia como proteína mesmo sem aumento do transcrito. A diferença média de acuidade em rd10 foi +0,1223 em P35 e +0,0017 em P60. Os números de linhas e animais não permitem uma estimativa longitudinal por animal. Resultados de Rp1 dependem da idade inicial. Preservação de células existentes continua uma explicação concorrente para o ganho.

No transplante em duas pessoas, a estrutura compatível com enxerto persistiu por 104 semanas em OCT, sem melhora microperimétrica local inequívoca. No PIONEER, dez participantes integraram um estudo aberto com objetivo primário de segurança. Com dispositivo, sete tiveram aumento de sensibilidade e seis atingiram o limiar de 0,6 log aplicado retrospectivamente. Houve um evento ocular de intensidade grave e transitório. O caso de 2021 integra esse programa. Os dados não demonstram visão natural restaurada ou autonomia duradoura. O papel do circuito preservado como modificador ainda requer comparação com ajuste por estágio, prática e uso do dispositivo.

## Mapa de mecanismos e decisões de investimento

A [matriz de oito percursos](MECANISMOS.csv) liga contexto genético ou clínico, defeito, estado celular, degeneração, reserva e oportunidade de teste. Cada etapa tem uma classificação local. ED indica evidência experimental direta no sistema identificado, AS associação, HP hipótese, EX extrapolação e SIM simulação. O [painel](../../Painel.html) permite comparar preservação, regeneração ou reposição e via funcional alternativa. A convergência é limitada. Há razões distintas para discordância entre um marcador e o desfecho seguinte.

**Evidência independente.** O painel reservado de Roushar restringe a interpretação do sinal observado em McKee. Os atlas de Menon e Yan testam uma explicação de expressão, sem replicar o estudo de pacientes. RPGR acrescenta outra etiologia à investigação de heterogeneidade. Os estudos de Wögenstein e Feng confrontam previsões de mecanismos distintos em domínios distintos. O suporte aumentou para a necessidade de condicionar a análise ao tipo celular e de avaliar processamento do RNA além da proteína. Nenhum mecanismo terapêutico recebeu validação independente em pacientes.

### Quatro hipóteses prioritárias e como enfraquecê-las

1. **RHO e sinalização.** O tráfego composto de Manian pode reduzir o erro ao prever Light acima de topologia e química. Aplicar a comparação B versus M3 do [protocolo original](../fase4/PROTOCOLOS/RHO.md), exigindo intervalo de ganho inteiramente positivo e direção mantida por segmento. Avaliar quanto sinal ainda varia entre trocas com tráfego semelhante apenas como exploração secundária. É o teste de maior valor imediato por reunir três dimensões na mesma substituição.
2. **Energia condicionada pela classe e pelo substrato.** A referência da mesma classe pode transferir melhor que uma média entre classes. Reservar sistemas biológicos com cones e dados de substrato, redox, energia e função vinculados. Igualdade ou pior erro frente a referências simples em novos sistemas enfraquece a hipótese.
3. **Processamento de IDUA.** Gly197Ala pode limitar a quantidade de transcrito funcional mesmo com atividade específica próxima da referência. O processamento endógeno normal em contexto informativo enfraquece essa explicação. Comparar com Arg100Gly e considerar epitélio e fotorreceptores separadamente.
4. **Estado glial e destino.** A entrada no ciclo pode ter consequências distintas conforme o suporte glial basal e o estágio. Testar se o estado inicial acrescenta previsão de maturação e função sobre estágio e sobrevivência em linhagens rastreadas. Ausência de ganho em unidades biológicas independentes enfraquece a hipótese. O contraste RPGR serve para avaliar confundimento por estágio e composição.

## Acesso, aquisição e próximos prazos

| Horizonte | Ação ordenada | Decisão que permite |
|---|---|---|
| 30 dias | Verificar liberação do S2 e condições do JAEB. Revisar [minuta Chen](MINUTA_CHEN.md) e [minuta RUSH2A](MINUTA_RUSH2A.md) antes de qualquer contato autorizado. Buscar apêndice PIONEER por biblioteca. | Distinguir bloqueio documental de falta real de medidas. Não enviar dados de participantes ao GitHub. |
| 90 dias | Quando autorizado e elegível, verificar hashes, escalas e filtros do S2 e executar Light. No JAEB, validar contagens publicadas e olho de estudo antes de abrir desfechos. Se persistir o bloqueio, priorizar séries isogênicas com estágio comparável. | Avaliar sinalização fora de posição e viabilidade do prognóstico sem usar seguimento como preditor. |
| 180 dias | Revisitar o embargo PMC anunciado para 30/04/2027. Comparar resultados com dados independentes de cones ou modelos de processamento de RNA, conforme disponibilidade. Solicitar revisão metodológica externa antes de decidir sobre manuscrito. | Avançar apenas se houver contribuição distinta, unidade experimental verificável e licença compatível. |

**Compras.** Nenhuma indicada agora. O acesso ao texto de Chen sem S2 e dicionário não resolve a análise. Para PIONEER, confirmar disponibilidade institucional e inclusão de protocolo e apêndice antes de considerar compra. Preços oficiais avulsos não confirmados. Os quatro materiais de métodos e atlas e as condições de acesso estão avaliados em [Pendências](PENDENCIAS_ACESSO.md). Não houve comunicação com autores ou custodiante, assinatura, compra ou submissão.

## Portas de qualidade

| Gate | Estado | Evidência e limite |
|---|---|---|
| G0 · base | PASSOU | [Histórico e SHAs](REVISAO.md). Branch descendente da Fase 4. |
| G1 · regressão | PASSOU | [Execução](../../manifests/fase5/logs/reexecucao.txt). 78 arquivos, 33 testes anteriores, 533 registros PRPF31 e controle RDH12. |
| G2 · proveniência | PASSOU | [168 registros](FONTES.csv), licenças, tabelas e hashes para entradas numéricas. Resumos sem cópia identificados. Há dependências de acesso explícitas. |
| G3 · protocolo | PASSOU | [Sete especificações](PROTOCOLOS/) versionadas antes dos respectivos contrastes, exposição anterior e diagnósticos posteriores identificados. |
| G4 · execução | PASSOU | [37 saídas](../../resultados/fase5/) com tabelas, cinco figuras e curadoria. Não houve execução de Light, OCT-980 ou RUSH2A individual. |
| G5 · avaliação preditiva no escopo executado | PASSOU | Retenção de posições, intervalos agrupados e condições metabólicas reservadas. O critério de ganho em RHO falhou. Em energia, um alvo por domínio não estabelece generalização. |
| G5 · validação biológica conjunta e prognóstico | BLOQUEADO | Faltam escores de sinalização, coorte licenciada, medidas conjuntas em cones e replicação de linhagens. [Entradas mínimas](PENDENCIAS_ACESSO.md). |
| G6 · revisão | PASSOU | [Revisão de outro agente](REVISAO.md), segunda implementação numérica de RHO e IDUA. Sem parecer humano externo. |
| G7 · reprodução | PASSOU | [82 hashes](../../manifests/fase5/integridade.csv), 24 testes novos e [reexecução com caches e testes offline](../../manifests/fase5/logs/apresentacao.txt). |
| G8 · síntese | PASSOU | Inventário, limites, matriz, PDF, painel e decisão de priorização. |

A execução dos gates verifica o processo e delimita o alcance dos resultados. A evidência sustenta os testes descritos acima. Não autoriza decisões terapêuticas individuais.
