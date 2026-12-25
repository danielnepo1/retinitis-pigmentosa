# Fase 4 · validação e limites das hipóteses sobre retinose pigmentar

**24 de dezembro de 2026 · Síntese executiva**

No teste de RHO com 119 substituições em 86 posições, **separar o tráfego em fundo da posição e desvio específico da troca não melhorou a previsão de expressão de superfície**. O erro absoluto médio foi 0,1081 com o escore único e 0,1096 com os componentes separados, em log10 de fluorescência. Ao refazer o treinamento em 2.000 reamostragens de posições, o intervalo de 95% do ganho foi de −0,00784 a +0,00589. A análise não estabelece equivalência entre os modelos.

Esta é uma comparação retrospectiva entre ensaios celulares. A pergunta primária sobre **sinalização sob luz continua sem resposta**. Não se obteve a tabela de escores finais de Chen. Também não se obtiveram dados individuais RUSH2A. Nenhum resultado autoriza inferir eficácia, segurança ou conduta para uma pessoa.

[Auditoria](AUDITORIA_BASE.md) · [Registro de trabalho](PLANO.md) · [Fontes](FONTES.csv) · [Execução reproduzível](REPRODUZIR.md) · [Revisão independente](REVISAO.md) · [Negativos](RESULTADOS_NEGATIVOS.md) · [Acesso](PENDENCIAS_ACESSO.md)

## Cinco eixos

| Eixo e estado | Evidência que foi possível obter | Consequência científica |
|---|---|---|
| [1. RHO](RHO.md) · executado parcialmente | 6.612 missense de Manian, 119 trocas de Roushar, 660 de McKee e 38 medidas únicas de estresse. Em Roushar, química e contexto sem ensaio tiveram MAE 0,4373. Incluir o tráfego já medido reduziu o erro para 0,1081 | O fundo ajuda quando só o desvio está presente e vice-versa, mas não houve ganho confiável sobre a soma. Não se pode usar o resultado para prever função de uma troca nunca ensaiada. Em McKee por segmentos, o MAE do modelo com tráfego foi 1,465 contra 0,197 da média simples |
| [2. USH2A](RUSH2A_ACESSO.md) · **BLOQUEADO POR ACESSO** | Política, formulário e literatura verificados. [Protocolo](PROTOCOLOS/RUSH2A.md) e contrato sintético com 10 testes. Nenhuma observação individual analisada | Prever EZ aos 48 meses no olho de estudo usando exclusivamente informação basal. Comparar persistência, EZ + sensibilidade média e o mesmo modelo com transição. O estudo de sobreposição de exames já existe. Não há resultado de predição aqui |
| [3. Transcriptômica](RNA.md) · exploratória | Confirmadas 20 colunas RDH12 idênticas em 21.862 genes. Quatro bibliotecas PRPF31, 18.553 células após o filtro principal, **um pool por condição e tempo**. Em D285, log2 da razão com pseudocontagem de CLRN1 de −0,329 em glia putativa de Müller e +0,254 em bastonetes putativos | Não se sustentou um sinal compartilhado estável. Entre 61% e 93% das células por biblioteca ficaram sem classificação. Linhagem e condição confundidas, sem p ou q por célula. RPGR apenas em metadados |
| [4. H01](METABOLISMO.md) · simulação exploratória | Cinco modelos, cinco cenários e 256 sorteios pareados. No combinado, a interação entre substratos e NAD variou de −0,00670 a +0,04550 entre os percentis 2,5 e 97,5. No teste sintético fora da faixa de treino, regra linear MAE 0,1128 contra média 0,0642 | A magnitude depende da formulação e dos parâmetros. A perturbação de capacidade em M4 equivale a mudar duas taxas em M3. Sem calibração conjunta de energia e função. RNA não mede fluxo |
| [5. Recuperação funcional](RECUPERACAO.md) · revisão dirigida | Oito estudos. H08 tem suporte pré-clínico limitado pela duração. Em H09, enxertos persistiram em duas pessoas por dois anos. Em H10, PIONEER avaliou segurança e percepção com dispositivo. Argus II teve comparações ligadas/desligadas favoráveis em tarefas delimitadas | Não se demonstrou integração funcional do enxerto, recuperação visual ampla ou comparabilidade entre estratégias. Distinguir percepção, tarefas específicas, mobilidade independente, eventos adversos e duração. Caso e série PIONEER não foram somados |

![MAE por posição e sensibilidades do contraste em RHO](../../resultados/fase4/rho/desempenho.png)

## Das hipóteses anteriores aos testes atuais

| Alegação avaliada | Estado | O que mudou ou foi preservado |
|---|---|---|
| 96 genes, 73 estritos, 480 pares, quatro agrupamentos por espaçamento | Reproduzida | EYS, PRPH2, RHO e USH2A. Só PRPH2 e RHO também passaram a busca por janela |
| Periodicidade robusta ou enriquecimento geral em bordas e pausas | Não reproduzida | Nenhum teste de espectro ajustado positivo. M01 e M02 sem apoio |
| M03 e diferença química independente de contexto | Parcialmente reproduzida | Associação no painel principal atenuada pelo controle do códon. Ganho de 5W0P inconclusivo |
| Decomposição histórica de RHO | Reproduzida | 19/59 e 54/59 acima ou no limiar 0,70. K296N e F9L repetidas. Não combinar com 40/115 do histórico de outro recorte |
| Melhor previsão de superfície ao separar componentes | Não reproduzida | Contraste desfavorável com previsões fixas. A incerteza com reajuste também é compatível com ganho pequeno |
| H04 e ganho em sinalização ou estabilidade medida | Não testada | Faltam escores de sinalização harmonizados e estabilidade experimental comparável. ΔΔG previsto não resolve a lacuna |
| H02, mesma direção de CLRN1 e STAT3 em todas as etiologias estudadas | Contradita nesse recorte | Ao incluir RDH12 há divergência. Em PRPF31 o sinal depende da classe e do tempo. Mecanismo glial permanece inconclusivo |
| M04 supera a média na reserva | Contradita nesse teste | MAE 0,609 contra 0,564. Não se rejeita todo mecanismo energético |
| M05, associação geral da rede com desfechos | Não reproduzida | 0 de 24 associações com q abaixo de 0,05 |
| H01, H03, H05–H10 e cinco combinações simuladas | Inconclusivas ou não testadas biologicamente | O simulador histórico foi reproduzido. Nenhuma combinação foi validada. O protocolo longitudinal não testa correção molecular H05 |

O [inventário inicial](REGISTRO_HIPOTESES.csv) preserva o estado anterior às análises. O [inventário atualizado](ESTADO_FINAL.csv) separa perguntas biológicas dos resultados de cada teste. As simulações e as classificações de prioridade históricas foram mantidas.

## Controle de qualidade

Os estados indicam a verificação feita em cada escopo. Um cálculo que reproduz números não converte a evidência em validação clínica.

| Gate | Estado | Justificativa e evidência |
|---|---|---|
| G0 | PASSOU | [SHA e auditoria](AUDITORIA_BASE.md), main em 2329406, branch isolada, sem AGENTS.md ou PR aberta na consulta |
| G1 | PASSOU | [30 comandos](../../manifests/fase4/logs/base.txt) no escopo reproduzível. Diferenças binárias nos PDFs com texto idêntico. Sem reconstrução de caches genômicos volumosos |
| G2 | PASSOU | [Manifesto](../../manifests/fase4/integridade.csv), referência proteica, duplicatas, escalas e exclusões. Vínculo de 1/89 colunas bulk não resolvido, sem uso como réplica independente |
| G3 | PASSOU | Posições, segmentos, comparadores e intervalos pareados em RHO. Correção nos três contrastes. Não aplicável inferência entre doadores com um pool por condição |
| G4 | PASSOU | [33 testes](../../manifests/fase4/logs/limpa.txt), incluindo nulo, ausências, duplicatas, incompatibilidades, vazamento e invariantes |
| G5 · dados reais acessíveis | PASSOU | Ensaios de superfície, estresse, razão de expressão e RNA executados com fontes públicas. Simulações segregadas |
| G5 · sinalização e RUSH2A | BLOQUEADO | Escores finais e dados clínicos autorizados ausentes. Nenhuma imputação de resultados |
| G5 · teste biológico H01 | BLOQUEADO | Sem medidas conjuntas comparáveis para ajuste e reserva independente |
| G5 · inferência clínica H08–H10 | NÃO APLICÁVEL | Extração documental, sem análise clínica individual |
| G6 | PASSOU | [Revisão computacional por outro agente](REVISAO.md), segunda implementação do contraste de superfície em cinco recortes e checagem de 12 reamostragens. Não houve revisão humana especializada nem reprodução independente de toda a literatura |
| G7 | PASSOU | [Executor em ambiente virtual limpo](../../manifests/fase4/logs/integrada.txt), caches conferidos, exit 0 e git diff vazio, inclusive retreino, tabelas e gráficos |
| G8 | PASSOU | Síntese, fontes, limitações, histórico preservado e acesso pelo README. Nenhum merge, publicação de artigo ou envio externo |

## Decisão editorial

**RHO** permanece candidato a uma nota metodológica após obtenção da tabela funcional e avaliação de anterioridade específica. A concordância de superfície já havia sido estudada. Não foi redigido manuscrito multidimensional com base nesse desfecho substituto. **USH2A** tem um protocolo local e [minuta em inglês](RUSH2A_ACESSO.md), sem manuscrito de resultados. Não há aprovação ética alegada ou submissão externa.

## Próximas três tarefas por impacto e viabilidade

1. **Obter e verificar o Dataset S2 de Chen.** Confirmar escala de Light, Dark e abundância, referência e exclusões. Aplicar a comparação congelada e medir discordâncias com tráfego. É a menor entrada capaz de responder à pergunta primária de RHO.
2. **Esclarecer elegibilidade e acesso RUSH2A.** Após autorização específica para contato, confirmar signatário, requisitos éticos, grade e inventário com o custodiante. Reproduzir denominadores da publicação em ambiente aprovado antes de abrir a comparação preditiva.
3. **Replicar o contraste celular com novas linhagens.** Priorizar contagens anotadas com doador e diferenciação recuperáveis, controles isogênicos e estágio comparável. Medir a robustez de CLRN1 e STAT3 dentro das classes e separar composição. Mais células do mesmo pool não resolvem o confundimento.
