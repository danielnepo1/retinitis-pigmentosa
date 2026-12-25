# Retina Lab · relatório científico e decisões

[Operar o motor](README.md) · [Resultados e identificadores](../../resultados/lab/reference.json) · [Auditoria](AUDITORIA.md)

**Conclusão.** Tráfego de rodopsina, indicadores metabólicos e marcadores gliais não bastam, isoladamente, para inferir recuperação da visão. Os resultados abaixo vêm de duas operações diferentes. A primeira verifica resultados conhecidos a partir de arquivos versionados. A segunda testa o comportamento do software com parâmetros assumidos. Não houve coleta nova, tratamento ou confirmação clínica.

## Reanálises exploratórias

| Eixo | Sinal favorável | Resultado contrário ou inconclusivo |
|---|---|---|
| [A · RHO](rho.md) | No painel dirigido de Scott por posição, o tráfego reduziu o erro frente à média em 0,181, IC nominal de 0,090 a 0,265. | 9 de 23 trocas com tráfego ≥ 0,70 tiveram sinal < 0,70. Cinco persistiram com margens. Em transferência para 20 posições, MAE de 0,449 para M3 contra 0,269 da média. A resposta a YC-001 também não melhorou o teste de superfície da Fase 5. |
| [B · Energia](energia.md) | Em Wögenstein, a referência de bastonetes WT foi melhor no contraste P23H que a média WT. | Feng mostrou erro de 0,738 para a proporção de NAD+ e 0,488 para persistência. Em Xue o repórter mudou de direção entre meios. O ganho em P4 incluiu zero e mudou de sinal com a escala. Nenhum desses sistemas calibra os demais. |
| [C · Glia](glia.md) | Em SMART o contraste de progenitor foi +4,037 pontos percentuais. | Ciclo foi −0,354 ponto percentual e o painel duplo não mostrou incremento. Há sinais opostos em 10x. CLRN1 variou de direção em RPGR. Falta replicação biológica independente nos pools. A acuidade rd10 admite preservação e integração como explicações rivais. |

As fichas vinculam protocolos, hipóteses, denominadores, fontes de parâmetros, referências simples e regras de abstenção. [Resultados negativos anteriores](../fase5/continuidade/RESULTADOS_NEGATIVOS.md) seguem válidos. As 20 duplicações em RDH12 e os limites de concordância de desfechos no PIONEER continuam registrados. O atlas, H01–H10 e a extensão de IDUA não foram reinterpretados como dez modelos biofísicos calibrados.

## Testes sintéticos do motor

Os valores são adimensionais. O tempo virtual τ de 0 a 4 não tem conversão fisiológica. Para a referência usamos o protocolo de cada família, oito unidades pareadas, semente 42, incremento u = 0,35, controle u = 0 e quatro intervalos. A entrada inicial de cada réplica soma um desvio uniforme entre −0,02 e 0,02 nos campos assinalados abaixo. Todas as condições da réplica compartilham esse ponto de partida.

- **A.** Abundância 0,8, tráfego 0,25 e sinal 0,3 variam inicialmente. Somente tráfego muda no tempo, por u × Δτ / 4. Dobramento desconhecido. No final, Δ tráfego +0,35225 e Δ sinal −0,000875. O cenário demonstra que o software representa discordância. Sinal constante é premissa. Nenhuma saída corresponde a um escore Chen.
- **B.** G e L variam inicialmente. Em M3 a capacidade k = 1 + u multiplica vL e vO. [Equações e conservação](energia.md). O Δ ATP final foi +0,02075, abaixo do critério. Não houve pares válidos para a fração de NAD+ no instante final, por censura no leitor. Nem os valores ausentes nem os censurados são zeros. M0 e M1 não representam redox. M3 e M4 coincidem sob a mesma capacidade.
- **C.** Sobrevivência 0,65 e marcador 0,2 variam inicialmente. Glia 0,8, ciclo 0,1 e reserva funcional 0,35. Marcador e ciclo somam u × Δτ / 4. No rival, novas células e diferenciação partem de zero e somam respectivamente u × Δτ / 4 e u × Δτ / 8 em índices separados. Integração e assistência ficam em zero, função e sobrevivência permanecem constantes. Organização desconhecida. O contraste entre rivais no marcador foi −0,0045. A indistinguibilidade foi construída para testar identificabilidade, sem atribuir benefício à proliferação.

Os parâmetros de A e C são condições arbitrárias de teste. Nenhum representa taxa, estímulo físico ou intervenção terapêutica. Os canais de observação sintéticos usam sinal normalizado, branco 0, padrão 1, erro uniforme independente ±0,01 e resolução 0,001. Uma leitura quantizada na resolução 0,001 igual a zero é registrada como tal. Valor não nulo abaixo de 0,015 recebe censura, acima de 1 satura. Falha técnica e ausência têm códigos próprios. O limiar de decisão 0,04 foi escolhido para o teste de software e excede a diferença máxima de dois erros com arredondamento, 0,021. Não é um limiar clínico. Os quantis de 2,5% e 97,5% descrevem réplicas, não intervalos de confiança de pacientes. Faltas no contraste primário impedem decisão. Os leitores de arquivos mantêm as escalas publicadas, sem adicionar ruído ou assumir independência entre linhas.

## Próximas investigações

A soma atribui notas de 0 a 3 para lacuna, discriminação, dados, economia e reprodução, com pesos 3, 3, 2, 1 e 1. As notas são julgamentos revisáveis. Empates ficam ordenados por título. Consulte as [parcelas](../../retina_lab/analysis/planner.py) ou execute `python -m retina_lab plan`.

| Prioridade / 30 | Decisão |
|---|---|
| 24 | **Chen S02 · bloqueado.** Validar a planilha final, controles, filtros, escala e versão antes de avaliar Light nas posições reservadas. Dark e abundância secundários. Não substituir por Scott, YC-001 ou OCT-980. |
| 21 | **ATP · executável.** Comparar M0–M4 mantendo semente, incremento e agenda. Examinar sensibilidade à escala nos arquivos de P4. Não converter RNA em fluxo. |
| 21 | **Glia · bloqueado para confirmação.** Buscar destino e função pareados por unidade. C só demonstra ambiguidade. |
| 16 | **USH2A · bloqueado.** Aguardar acesso autorizado ao longitudinal RUSH2A para validar por pessoa. |
| 15 | **IDUA · próxima extensão.** Ampliar o resumo regional do EPR mantendo os quatro pares e controles de cobertura. |

## Gates de engenharia

| Gate | Estado | Evidência |
|---|---|---|
| G0 | PASS | [Base, PRs, atribuição e SHA](BASE.md) |
| G1 | PASS | [Relógio, retomada, concorrência e ausência de leitura futura](../../tests/lab/test_engine.py) |
| G2 | PASS | Sete canais sintéticos, três leitores exploratórios e onze entradas bloqueadas. [Testes dos leitores](../../tests/lab/test_archive.py) |
| G3 | PASS | [Scott e verificação por posição](../../tests/lab/test_rho_lab.py) |
| G4 | PASS | [Controles e limites numéricos](../../manifests/lab/tests.log), [auditoria de transferência](AUDITORIA.md) |
| G5 | PASS | Três protocolos e adaptadores. [Energia](../../tests/lab/test_energia.py) e [glia](../../tests/lab/test_glia_lab.py) |
| G6 | PASS | [Chromium, 1440 e 390 px](../../manifests/lab/browser.log), sem ensaio em dispositivo iOS físico |
| G7 | PASS | [Cópia limpa sem dependências externas](../../manifests/lab/clean.log), [90 regressões históricas](../../manifests/lab/regression.log) |
| G8 | PASS | [Revisão técnica por agente separado](AUDITORIA.md), sem aprovação de merge |
| Confirmação biológica prospectiva | BLOCKED | Faltam dados independentes adequados. Nenhum instrumento foi classificado como calibrado. |

A execução distribuiu o trabalho por dependência. N0 cobriu scripts, hashes e comparações. N1 e N2 cobriram montagem, bancada e integração. Três agentes N3 implementaram os adaptadores em paralelo. A coordenação reuniu o núcleo, instrumentos e estatística. Outro agente realizou a revisão N4, repetida após corrigir a solicitação de tempo anterior ao checkpoint e a divergência entre código carregado e disco. Os níveis indicam escopo e não uma alegação de troca de modelo.
