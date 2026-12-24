# Revisão independente da Fase 4

Escopo: leitura em modo somente leitura do protocolo RHO congelado em 5df88c4, auditoria-base, quatro protocolos, scripts e testes novos; revisão dos CSV de RHO e documentação disponível de metabolismo, RUSH2A e recuperação. Nenhum arquivo do repositório foi editado. A checagem por SVD foi adaptada para scripts/fase4/rho_auditar.py. Os protótipos do revisor ficaram no cache de trabalho. Nenhum download ou acesso externo nesta revisão.

## Verificações concluídas

- Protocolo RHO não difere de 5df88c4.
- Nove hashes históricos de fontes RHO conferem com os arquivos em /workspace/rhocache.
- F foi reconstruído diretamente do suplemento Manian, retirando todas as 119 variantes Roushar de cada posição. Concordância com a matriz até 5e-10. Não há rótulos Roushar no fundo e sensibilidades conservam a exclusão original.
- Regressão independente por sistema aumentado e mínimos quadrados, sem chamar o preditor do repositório: M3 e S nos cinco recortes, predições concordam até 5e-10. MAE agregado por posição e bootstrap pareado PCG64 4701 com 10.000 amostras reproduzidos.
- Total Roushar: 119 variantes/86 posições; MAE M3 0,108081620812; S 0,109621222800; ganho M3−S −0,001539601988. IC nominal [−0,002227759101; −0,000887736024]; Bonferroni [−0,002389316132; −0,000749948940]. Todos os recortes têm direção negativa, mas IC ajustado por segmentos e ambos-métodos cruza zero.
- Retreino exploratório: código mantém todas as cópias da posição fora do treino quando ela está no teste. Regressão ponderada independente, sem expansão de linhas, conferiu 12 sorteios ridge/OLS até 1,23e-15. Não repeti os 2.000 sorteios completos. CSV informa IC95 ridge [−0,007838717; +0,005891546] e OLS sem B [−0,003072247; +0,001609993].
- 31 testes unittest Fase 4 passaram, incluindo controles RHO de alvo constante, perturbação de rótulos retidos, escala, HGVS, duplicatas e exclusão do conjunto-alvo.

## Interpretação que deve permanecer explícita

1. Ausência de ganho da decomposição não demonstra superioridade biológica universal do escore único. O efeito é pequeno; T=F+D, a decomposição altera a parametrização e a penalização ridge; IC com retreino cruza zero. A extensão é pós-hoc e não substitui o protocolo congelado.
2. Ganho de M3 sobre B em superfície não responde à pergunta primária de sinalização. Manian mede experimentalmente a própria troca e já usou Roushar como referência; não é predição de variante sem ensaio nem validação cega independente.
3. McKee por segmento tem apenas três folds e desempenho absoluto ruim: MAE B 1,57287 e M3 1,46504 contra M0 0,19730. Ganho incremental isolado não indica utilidade preditiva. M0 pode ter Spearman muito negativo em LOPO por construção da média que omite a posição.
4. RNA: pools, linhagens e tempos não são réplicas independentes; p/q ausentes estão corretos. Composição é a recuperada após QC e anotação exploratória, com grande fração não classificada (principal: 61,1% a 92,7%). Sem EmptyDrops/SoupX/DoubletFinder, não converter isso em abundância tecidual. CLRN1/STAT3 divergentes no conjunto completo; excluir RDH12 muda o diagnóstico para consistente, revelando dependência etiológica.
5. Metabolismo: balanço/convergência validam o simulador, não a fisiologia. M3=M4 na capacidade basal e duplicar capacidade equivale a reescalar vL/vO; já reconhecido no texto e nos testes. Quantis de parâmetros assumidos não são IC clínicos, e holdout da equação geradora não é validação biológica.
6. RUSH2A permanece contrato sintético, bloqueado por acesso; testes não cobrem uma pipeline clínica completa nem executam a previsão de 48m. Recuperação distingue resposta à luz/tarefas selecionadas de eficácia comparativa e não soma caso PIONEER à série como replicação.

## Limites da revisão

Não reexecutei as matrizes completas de scRNA nem a busca bibliográfica externa, não verifiquei independentemente cada afirmação dos artigos e não reexecutei todo o retreino de RHO. Conferi dados/artefatos locais e lógica. Documentos finais RHO/RNA ainda não estavam presentes na leitura inicial; não atesto textos que sejam escritos depois deste parecer. Não identifiquei erro numérico bloqueante nos contrastes RHO reconstituídos.

Observação de robustez futura, sem impacto demonstrado nos CSV atuais: lodo() conta datasets previstos mesmo quando não há contrastes elegíveis; se usado com fontes faltantes, status_global pode ser consistente com n_datasets inflado. Nos dados atuais todos os três datasets têm contrastes elegíveis; a tabela atual não é afetada.
