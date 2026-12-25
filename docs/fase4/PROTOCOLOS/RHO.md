# RHO v1 · 24/12/2026 UTC

Especificação local anterior às novas estimativas. Conhecemos os agregados, artigos e linhas de Manian e Roushar. Reexecutamos a Fase 3 e consultamos métodos de Chen e nomes de arquivos no notebook, sem abrir tabela numérica de sinalização. Análise retrospectiva, sem cegamento ou pré-registro externo. Mudanças exigem nova versão, justificativa e rótulo exploratório.

## Perguntas

**Primária biológica.** Acrescentar o tráfego de Manian à topologia e química reduz o MAE da atividade sob luz de Chen em posições novas? Usar Light final, sinônimas em 1 e paradas em 0, maior indica mais sinal. Não substituir por Light/Dark. Escuro e abundância total secundários. Scott separado se referência e direção verificáveis. Sem tabela com escala verificada, marcar bloqueado. EL2–TM6 não cobre a proteína inteira.

**Pergunta executável distinta.** Para prever log10 da intensidade de superfície Apo de Roushar (log10 da fluorescência, maior indica maior expressão), quanto se ganha separando o tráfego em fundo e desvio versus escore único? Testar ainda cada componente na presença do outro. Manian fornece uma covariável experimental medida na própria troca. Não equivale a prever uma troca nunca ensaiada. Roushar já foi referência de Manian. Diagnósticos secundários com estresse do RE log2 de Manian (maior indica maior estresse) e razão de superfície de McKee (com/sem condição do estudo, maior indica aumento relativo). Não são estabilidade ou sinalização.

Uma observação por troca missense, P08100 v250 sequência 1, 348 aa, MANE NM_000539.3. Aceitar proteína em uma ou três letras, p. com ou sem parênteses. Exigir posição 1-based válida, resíduo original idêntico e alfabeto padrão. Sem inferir isoforma ou DNA ambíguo. Excluir deleções, stops, sinônimas e complexas. Colapsar duplicatas idênticas, conflitos interrompem. Excluir ausentes sem imputar. Mínimo 20 posições. Em Light omitir C264F como no notebook e declarar conflitos com edição final.

## Comparações

Ridge com intercepto livre, penalização 1 e padronização no treino, sem ajuste de hiperparâmetros. M0 média do treino. M1 identidade original, classe topológica e posição fracionária. M2 identidades dos aminoácidos, Grantham, diferenças absolutas de hidropatia e carga simplificada. B une M1 e M2 sem duplicar colunas. M3 une B ao tráfego composto T de Manian. M4 acrescenta contatos 5W0P a 10 Å da Fase 3 apenas no subconjunto válido, recalculando M3 nas mesmas linhas. Sem conservação se não harmonizada. Clínico apenas descritivo.

Em Roushar, F é a média de Manian excluindo de antemão **todas** as trocas da tabela-alvo na posição, inclusive de treino e as retiradas em sensibilidades. D = T − F. Comparar B+F, B+D e B+F+D (S) com B e M3. Reportar se F faltar. Não decompor posições saturadas sem fundo independente. Nenhuma média com rótulos retidos. Prever também T em Manian apenas com M0, M1, M2 e B, sem T, F ou D.

Omitir toda uma posição por vez e em sensibilidade um dos 15 segmentos UniProt por vez (se ≥2). Para T usar cinco blocos por resto da posição dividido por 5 e os mesmos segmentos na sensibilidade. Partições idênticas por análise. Reajustar superfície Apo retirando a janela [45%,55%) pelo ponto médio do resíduo, limitando aos dois métodos de tráfego presentes e retirando todas as posições de descobertas/rho_pares.csv, separadamente. Abster se cobertura insuficiente.

## Decisão

MAE com peso igual por posição, ganho = MAE do comparador menos MAE ampliado. RMSE com mesma ponderação e Spearman das trocas secundários. Intervalos percentis de 95% com 10.000 reamostragens pareadas de posições sobre previsões fixas, PCG64 semente 4701, sem incerteza do retreino. Um teste primário de sinalização B versus M3. Exigir IC todo positivo e direção mantida por segmento. Limite superior ≤0 contraria ganho naquele ensaio, cruzar zero é inconclusivo. Na família de superfície, três contrastes (M3, B+F, B+D versus S), usar também intervalos simultâneos de Bonferroni 1−0,05/3. Exigir limite inferior ajustado positivo e direção preservada em todas as sensibilidades estimáveis para sustentar cada ganho. Demais intervalos nominais exploratórios. Controle sintético com alvo constante e perturbação dos rótulos retidos. Sem classificação clínica.

Perfis descritivos apenas se houver sinalização na escala confirmada, com T baixo <0,70 e Light relativamente preservado ≥0,70, situação oposta, ambos baixos ou ambos acima do corte. Sem sinalização, marcar inconclusivo. Examinar discrepâncias contínuas por erro retido. Discordância entre ensaios de superfície não estabelece função preservada.
