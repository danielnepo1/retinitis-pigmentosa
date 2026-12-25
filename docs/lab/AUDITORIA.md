# G8 · Revisão independente da validade computacional

**PASS com ressalvas para o incremento de software examinado.** Revisão técnica realizada por agente separado, sem participação no ajuste ou na implementação. Escopo restrito às reanálises retrospectivas, ao funcionamento dos cenários sintéticos e à rastreabilidade local. A confirmação biológica externa permanece **BLOCKED**. Nenhum parecer médico ou autorização de integração foi emitido.

## Material conferido

A base foi `ccc61e0bb7a6009564d788b64571cff892784b5e`. Comparei os 59 arquivos herdados listados na versão examinada de [inputs.json](../../manifests/lab/inputs.json) diretamente com os objetos da base por `git show` e SHA-256. Todos coincidiram. As três outras entradas são os novos protocolos. O identificador da cópia de trabalho auditada, anterior ao commit, foi `7011c5624f1f54627c0f461640e08c5785e4512537db8d9a3b5699f49a1b1c51` (SHA-256 da concatenação dos 15 arquivos Python em `sorted(Path('retina_lab').rglob('*.py'))`). Mudanças posteriores exigem nova conferência.

Reexecutei os verificadores das três edições históricas (78, 82 e 97 arquivos) e os 29 testes então presentes em `python -m unittest discover -s tests/lab -v`. Todos passaram. Em diretório temporário separado, comecei as três simulações em τ = 0, confirmei a ausência de análise nessa etapa, retomei até τ = 4 e confrontei o resultado com o replay integral. Houve 240, 160 e 240 leituras virtuais, respectivamente. Os três ZIPs inspecionados continham código, protocolos, estado sintético e informação de proveniência, sem arquivos CSV de participantes. Para reprodução, ainda é necessária a base indicada.

## Recálculo independente

Li diretamente os CSV com a biblioteca padrão sem invocar os adaptadores para obter os valores da tabela.

| Pergunta | Conferência | Consequência |
|---|---|---|
| A · Tráfego alto implica sinal alto? | Juntei [Scott](../../manifests/fase5_ext/rho_s2.csv) e [Manian](../../manifests/fase5_ext/rho_manian.csv) por troca. Das 34 trocas, 23 tinham T ≥ 0,70. Nove tiveram sinal < 0,70 e cinco persistiram com as margens. | Contraexemplos no painel dirigido. A seleção impede inferir prevalência. |
| A · Transferência | Em [predicoes.csv](../../resultados/fase5_ext/rho/predicoes.csv), filtrei colônias **e** partição de transferência. As 20 posições retidas não se sobrepõem às 33 do treino. Recalculando o erro absoluto por posição e tomando a média obtive 0,268599 para M0 e 0,449454 para M3. | M3 perdeu para o controle simples. Incluir também as partições internas das colônias violaria essa separação. |
| B · NAD+ antecipa ATP? | Dividi as [médias de cada ensaio RCS](../../resultados/fase5/metabolismo/feng_grupos.csv) pela respectiva média basal. ATP 1,487739 e NAD+ 2,225461. Erro da razão constante 0,487739 e da proporcionalidade 0,737722. | A proporcionalidade falhou nesse contraste. As médias não formam pares de animais. |
| C · Dois painéis gliais convergem? | Em [perfis de Lee](../../resultados/fase5/glia/prox1_perfis.csv), usei SMART, linhagem, filtro principal e peso igual por arquivo. Diferença entre os contrastes em d4 e d0 de −0,354369 pp para ciclo e +4,036569 pp para progenitor. | Há discordância entre os painéis. Não se pode deduzir integração. |
| C · Uniformidade glial | Recalculei CPM e elegibilidade em [pseudobulk](../../resultados/fase5/glia/organoides_pseudobulk.csv). Das 24 comparações, 21 passaram os pisos. CLRN1 em RPGR com anotação publicada variou de +1,395678 em D150 a −3,044705 em D200 na escala log₂ com pseudocontagem. | Não se sustenta direção uniforme. Repetir anotações do mesmo pool não cria unidades independentes. |

No teste de paridade de B, comparei ainda o [integrador histórico](../../scripts/fase4/metabolismo.py) com o [novo](../../retina_lab/adapters/energia.py) usando os 256 vetores de `sample(256)`, M0–M4, cenário nulo exceto capacidade dobrada em M4, 4 τ e passo 0,02. Diferença absoluta máxima zero nos oito estados finais nas 1.280 comparações. Essa concordância testa o porte do algoritmo.

## Vazamento e reservas

- A rotina de predição local de A exclui a posição inteira ou o segmento antes do ajuste de M0 e T. B e M3 nesse painel usam previsões arquivadas. Não refiz o ajuste original ou os intervalos de reamostragem. Em energia, a função de previsão de Feng recebe as referências e o preditor sem o alvo ATP do grupo de teste. A inclinação que usa Feng inteiro é aplicada depois em outro estudo. Wögenstein e Xue têm saídas separadas.
- Não há ajuste autônomo com acesso a novas respostas reservadas no escopo revisado. Os agregados históricos são públicos e conhecidos. A separação por função e partição não garante sigilo de futuras entradas. Antes de habilitar ajuste com inéditos, separar armazenamento e acesso do avaliador e do ajustador. Chen Light continua bloqueado. Scott não o substitui.
- A mantém sinal constante por construção. Em C os rivais têm a mesma trajetória do marcador e o erro máximo por par, incluindo arredondamento, é de 0,021 u.a., inferior ao limiar de 0,04. Portanto, a incapacidade de distingui-los é programada. Com incremento zero, os próprios rivais coincidem. Essas saídas servem para verificar o raciocínio do simulador. Os intervalos empíricos descrevem as réplicas virtuais.
- Na primeira versão inspecionada, pedir `until=0` após a conclusão da mesma identidade devolveu a execução previamente concluída. Havia também risco de identificação incorreta se o código em disco mudasse com o servidor em memória. Ambos os problemas foram corrigidos e reconferidos abaixo.
- A auditoria incidiu sobre o código e os derivados locais. Não houve nova coleta das fontes primárias, teste cego prospectivo ou validação em seres humanos. O ranqueamento usa pesos de julgamento e não estima benefício terapêutico.


## Verificação após as correções

**G8 · PASS com as limitações científicas acima.** Na edição final examinada, o SHA-256 pelo mesmo método para os 16 arquivos Python foi `a684531b1284ee085cbfeff401229239226d0f4d2cdd2c5542851b890f895ae4`. Reexecutei `python -m retina_lab verify` e `python -m unittest discover -s tests/lab -v`. Os hashes A/B/C foram idênticos às referências. Os 30 testes passaram, inclusive `test_no_future_readout_or_stale_code`. O ensaio de navegador em Chromium também passou em 1440 e 390 pixels.

- **Parada virtual corrigida.** Nos três protocolos, confirmei em armazenamento temporário que uma nova parada em τ = 0 depois de τ = 4 é recusada. A pausa inicial, a retomada e o replay mantiveram os resultados esperados.
- **Proveniência corrigida.** O motor compara os hashes em disco à edição carregada. O teste de regressão simula o descompasso e confirma o bloqueio do congelamento de uma simulação e da reanálise até reiniciar o processo.
