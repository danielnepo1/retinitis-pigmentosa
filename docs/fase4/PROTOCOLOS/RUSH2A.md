# RUSH2A — protocolo prospectivo local v1.0.1

Emenda editorial de 24/12/2026 ao original em 581dac3. Corrige o caminho do rascunho após mover a pasta, espaços e grafia. Preserva variáveis, critérios e análises. Nenhum desfecho foi acessado.

Estado: **BLOQUEADO POR ACESSO**. Protocolo escrito antes de qualquer dado individual; execução atual limitada a contrato e testes sintéticos. Nenhuma validação clínica, efeito estimado ou alegação de novidade. Eixo 2: N4, perfil 3/2/2/3/3.

## Pergunta única

A sensibilidade média dos pontos de transição funcional **da perimetria estática basal** acrescenta previsão da **área EZ OCT aos 48 meses, mm²**, além de área EZ e sensibilidade média estática basais? O desfecho estrutural não representa benefício visual ou efeito causal. A fonte 42986169 já estudou overlay SP–OCT e os outros três artigos já estudaram FTP e história natural; a pergunta incremental permanece não testada aqui.

## População, olho, visitas e qualidade

Somente coorte primária RUSH2A, ≥8 anos, USH2A bialélico confirmado segundo adjudicação original, rod-cone degeneration, BCVA basal ≥54 letras, III4e ≥10° em todos meridianos e fixação estável. Usar exclusivamente indicador de **olho de estudo original**, definido pela melhor BCVA basal; não recriar a regra em empate, não escolher pelo seguimento ou resultado. Sem indicador inequívoco, excluir com motivo. Um participante é uma unidade; pontos e repetições não são participantes.

Usar visita nominal 48 meses e tempo decorrido original, aceitando apenas janela 48±6 meses, reportando distribuição; se houver mais de uma, usar menor distância a 48 meses, desempate pelo identificador original em ordem lexical. Não substituir por visita posterior. Visitas intermediárias não são preditoras. Análise principal exige EZ basal e 48 meses graduáveis, mesma unidade área mm² (nunca largura µm), grid estático original confirmado e pelo menos duas das três repetições basais válidas. Teste válido: completo, grid correto, qualidade aprovada pelo reading center e reliability factor ≤30. Sensibilidade de robustez pré-especificada: exigir três repetições e excluir false-positive ≥15% quando esses campos existirem. Não presumir que ausência de flag significa aprovação.

O formulário diz 185pt grid e 186 limiares. 40157442 chama de 186-pontos historicamente185; 42986169 confirma centro testado duas vezes. Dicionário deve resolver IDs, localização e repetição. Calcular média das medições duplicadas do mesmo local dentro da repetição; depois média entre repetições válidas; todos os locais usados exigem as mesmas repetições válidas. Sem mapa oficial de adjacência periférica e convenção de média global, bloquear derivação, sem reconstruir vizinhos por proximidade ou OCT. Valor de ponto não visto/abaixo da faixa não vira zero por conveniência: aplicar apenas codificação explicitada pelo custodiante e conservar flags de censura.

## Uma única definição da transição

Adaptação explícita da regra publicada em 39382872/40157442: para cada local estático basal com sensibilidade média ≥8 dB e 1–4 vizinhos adjacentes mais periféricos fornecidos pelo grid oficial, calcular fração com queda ≥7 dB. Candidato exige ao menos um vizinho qualificador. Selecionar todos os candidatos da maior fração, depois incluir o grupo inteiro da fração seguinte até haver ≥5 locais; preservar empates, sem ordenar pela EZ ou pelo desfecho. Se menos de 5 candidatos, excluir análise principal com motivo. O único preditor adicional é a média basal dB desses locais (MSFTP_SP_BL). Publicar que a agregação de ≥2 repetições e preservação integral de empates são escolhas locais prospectivas, não reprodução literal de todas variantes publicadas. Não testar definições alternativas, cortes ajustados pelo exame de 48 meses, ribbons OCT, MP ou dados de seguimento para otimizar a seleção.

## Modelos e avaliação congelados

Comparar três previsões na mesma amostra e partições: P=EZ basal (persistência); B=regressão linear com intercepto+EZ basal+sensibilidade média estática basal; A=B+MSFTP_SP_BL. Sem interações, seleção por significância, pesquisa de hiperparâmetros ou outros preditores. Padronização dos preditores usa apenas treino. Regressão ordinária por QR/SVD; matriz singular torna a execução bloqueada, sem escolher outro modelo após ver desempenho. Valores previstos negativos são reportados como extrapolações; apresentar também sensibilidade com piso zero igualmente aplicado a A e B, sem substituir principal. Nenhum teto artificial.

Validação interna apenas: cinco partições por participante, aleatorização fixa com semente 4702 sobre IDs ordenados. A mesma atribuição serve aos três modelos e a todos os olhos/visitas do indivíduo, caso tabelas auxiliares os contenham. Sem partição por ponto, olho ou visita. Exigir ≥50 participantes completos e ≥10 por partição de teste; abaixo disso, registrar insuficiência e não executar comparação inferencial. Separar eventual validação externa como novo protocolo/coorte; não chamar o resultado interno de validação independente.

Principal: MAE out-of-fold mm² e diferença pareada MAE(A)−MAE(B), e A−P; valores negativos favorecem A. Reportar calibração out-of-fold (intercepto/slope de observado versus previsto; viés médio), dispersão das previsões, erro por quantis de EZ basal predefinidos pelos dados de treino, sem mudar o modelo. Incerteza: 2000 reamostragens de participantes, mesmas unidades e multiplicidades para todos modelos, intervalo percentil 95% da diferença de erros absolutos out-of-fold. Intervalo é condicional às partições e previsões fixas, não capta toda incerteza de seleção/treino; informar essa limitação. Inferência exploratória, sem p-valor confirmatório. Nenhuma potência ou diferença clinicamente importante foi estabelecida.

## Perdas, piso, teto e restrição de faixa

Fluxo por etapa com denominadores: elegível, indicador olho, repetições/qualidade, ≥5 FTP, OCT basal, OCT aos 48 meses, janela, completo. Não imputar desfecho nem usar last-observation-carried-forward para perda: persistência é somente comparador preditivo. Comparar EZ e SP basais, qualidade e presença de FTP entre completos e perdidos; causas desconhecidas continuam desconhecidas. Se viabilidade permitir futuramente, qualquer ponderação por perda exige emenda anterior ao acesso; não implementada agora.

Descrever pisos e tetos instrumentais conforme dicionário, fração de pontos censurados e EZ=0; não remover pisos após observar desempenho. Repetir métricas descritivas nos subgrupos pré-fixados EZ basal>3 mm² e ≤3 mm², SP média>4 dB e ≤4 dB; nada de novos ajustes. Esses limiares vêm da literatura e restringem alcance, não critérios de eficácia. Amostra de melhor olho/coorte primária e exclusão por qualidade restringem generalização para RP avançada, outros genes e ambos olhos. Edema/catarata/cirurgia são flags de sensibilidade descritiva, sem ajuste pós-hoc ad hoc.

## Conferência obrigatória antes de modelar

Conferir com release/dicionário e reproduzir denominadores compatíveis, sem forçar identidade entre análises: 127 inscritos; 105 primários; 103 SP com ≥2 tempos; 80 KP pareados (40157442); 101 OCT e 94 MP com ≥2 tempos (40324556); 95/103 completaram visita de 4 anos (39382872); 315 overlays basais esperados, 279 disponíveis/96 olhos, 92 testes aos 48 meses/86 overlays graduáveis (42986169). Esses valores não são o n de pares completos do presente protocolo. Qualquer divergência exige log e esclarecimento antes de resultados; manutenção legítima de release pode explicar diferença, sem editar a fonte.

## Portões e decisão

Exigir autorização documentada, DTPA/termos aplicáveis assinados por pessoa competente, determinação ética formal apropriada (aprovação/dispensa/não pesquisa humana conforme jurisdição, nunca autodeclarada), armazenamento fora do Git com acessos mínimos e prazo de eliminação. Conferir dicionário, grid, variáveis e contagens antes de destravar. Não publicar IDs, genética individual, imagens ou tabelas de pequena célula. Publicar somente agregados permitidos e código aprovado.

Avançar a uma replicação somente se ganho incremental pontual ocorrer contra B e P, intervalo não indicar dano relevante e calibração/qualidade forem aceitáveis sob critérios definidos com especialistas antes de dados; isso não confirma biomarcador. Se intervalo inclui zero, resultado inconclusivo; se MAE não melhora, não sustenta incremento; falha de acesso, grid, n ou qualidade implica bloqueio. A ausência de limiar clínico validado impede declarar utilidade clínica mesmo com MAE menor.

Fontes primárias: [42986169](https://pubmed.ncbi.nlm.nih.gov/42986169/), [40324556](https://pubmed.ncbi.nlm.nih.gov/40324556/), [40157442](https://pubmed.ncbi.nlm.nih.gov/40157442/), [39382872](https://pubmed.ncbi.nlm.nih.gov/39382872/). Auditoria e rascunho: [RUSH2A_ACESSO](../RUSH2A_ACESSO.md). Contrato não recebe dados clínicos: `scripts/fase4/rush_contract.py`.
