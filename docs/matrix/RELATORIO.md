# Matrix 3.0 · O que a retina virtual consegue prever

**A evidência mais forte desta edição é uma comparação de espessura em cortes de OCT ocultos.** Em 20 volumes saudáveis, uma spline com contornos manuais nos cortes vizinhos reduziu o erro absoluto médio de 1,436 para 1,356 pixel. Ao medir onde cada fronteira estava, o erro médio aumentou nas cinco. Uma reconstrução pode acertar a espessura mesmo quando desloca as duas bordas na mesma direção.

[Executar a Matrix](README.md) · [Fontes e permissões](CATALOGO.md) · [Contas de conferência](AUDITORIA.md) · [Sete relatórios](../../manifests/matrix/)

## 1. Reconstrução e segmentação

O [experimento de OCT](OCT.md) usa 530 cortes correspondentes a 1.590 traçados de três avaliadores. Os algoritmos recebem 275 cortes de apoio. A avaliação compara 255 cortes intermediários reservados com o consenso manual. Resta uma coluna sem consenso entre 130.560 colunas de avaliação. Cinco divisões separam volumes inteiros na seleção da suavização. Cada volume tem peso igual.

| Origem das âncoras | Erro nas âncoras | MAE linear nos ocultos | MAE spline nos ocultos | Leitura |
|---|---:|---:|---:|---|
| Consenso manual | Referência | 1,436 px | 1,356 px | Isola o erro de interpolação |
| Segmentador inicial nos TIFFs | 5,616 px | 5,075 px | 5,064 px | Mede a cadeia automática inicial |
| Revisão exploratória | 1,490 px | 1,769 px | 1,635 px | Ajustada depois de inspecionar os erros |

- Com âncoras manuais, o ganho médio da spline foi **0,080 px**. O intervalo condicional de 95% foi de 0,027 a 0,134 px em 10.000 reamostragens pareadas por volume. A discordância média entre pares de avaliadores foi 1,355 px. Discordância de anotação e erro de previsão respondem a perguntas distintas.
- O segmentador inicial aumentou o erro da spline em 3,708 px. O intervalo condicional foi de 0,785 a 8,551 px. A revisão que passou a procurar suporte em duas bordas ainda precisa de novos volumes independentes. Permanece selecionável como análise exploratória.
- Os testes medem distâncias numa grade 2D de 512 × 512 px. A ordem dos cortes orienta a vista 3D. O acervo não estabelece escala por eixo, espaçamento entre cortes, registro espacial ou identidade única de pessoa com a confiança exigida. Não há medidas em micrômetros, densidade de células ou volume físico. A amostra saudável não testa retinose pigmentar.

## 2. Transferência e limites biológicos

| Ensaio | Resultado observado | Decisão |
|---|---|---|
| [Rodopsina](RHO.md) | Treino com 653 trocas em 47 posições. Em 102 trocas de outras 74 posições, o MAE de superfície passou de 0,399835 para 0,421316 log₂ ao incluir resposta a YC-001. IC do ganho de −0,045864 a +0,002019. | Conservar o comparador simples. A transferência retrospectiva não prova atividade sob luz ou visão. |
| [Energia](ENERGIA.md) | 216 leituras gráficas das curvas principais e 159 vértices do suplemento. No grupo P23H/+, MAE de 0,01338 ns sem lactato e 0,08634 ns com lactato. A média WT alinhada ao basal obteve 0,01362 e 0,08626 ns. | A ordem muda com a condição e com a digitalização. Sem vantagem robusta. Manter tempo de vida de fluorescência em ns e tempo experimental em minutos. |
| [Eletrorretinograma](ERG.md) | 20 marcações de onda a em um arquivo animal. Erros médios de 10,846 µV e 2,225 ms. Em seis repetições, zero superou as previsões baseadas em traçados anteriores. | Leitura instrumental demonstrada. Não há validação fisiológica de uma população nem localização espacial do sinal. |
| [Tecidos](TECIDO.md) | O sinal regional de IDUA depende do corte mínimo de núcleos. Com mínimo de 20 e pseudocontagem 1, duas das quatro omissões de doador produziram contraste positivo e duas negativo. CLRN1 varia com estágio e seleção celular. | Conservar o resultado negativo de estabilidade. Transcrição não demonstra atividade enzimática ou suporte funcional. |
| [Progressão USH2A](PROGRESSAO.md) | O protocolo de software foi exercitado em 74 casos completos artificiais. **Zero participantes clínicos**. | F1. Nenhuma previsão de paciente ou progressão real. |

## 3. Decisão por etapa do plano

| Etapa | Entrega | O que ainda impede avançar |
|---|---|---|
| 1 · Base | Catálogo, identidade por conteúdo, comparadores, testes de separação, avaliação em CLI privada e [dimensionamento](DIMENSIONAMENTO.md) | Custódia institucional, autorizações e identificadores estáveis de unidades independentes para novos estudos |
| 2 · RHO | Reajuste dos modelos, transferência, resíduos, intervalos de previsão e sensibilidade a mudanças de amostra | Controle repetido por lote, referência de superfície e fonte funcional compatível |
| 3 · OCT | Dois ensaios F2, revisão exploratória, tabela privada por volume e visor com observação, previsão, diferença e discordância | Metadados físicos, identificadores de participante e nova amostra com a doença |
| 4 · Energia | Reanálise F2 dos sinais e rotina para séries por animal com separação por lote e animal | O depósito Dryad respondeu HTTP 403. As séries brutas e seus vínculos continuam sem verificação. |
| 5 · Confirmação | [Registro de previsão, comparação única e dois pareceres](VALIDACAO.md) exercitados com dados sintéticos | Uma reserva inédita, versão congelada, critérios prévios e decisões humanas independentes |
| 6 · Integração | Medidas de cada modalidade preservadas no próprio domínio | Faltam anatomia e função medidas na mesma unidade, região e visita, além de comparação independente do modelo conjunto |

**Estado de confiança.** Seis relatórios F2 de reanálise e um F1 de simulação. Nenhum modelo foi promovido a F3 ou F4. A próxima prova prioritária é congelar a revisão automática antes de avaliar outro conjunto de OCT com pessoa, olho, visita, espaçamentos e orientação conhecidos. Para alegar desempenho em retinose pigmentar, a reserva precisa representar a doença e permitir avaliar região e gravidade. Uma coleta funcional local corregistrada é necessária para testar a ligação com visão.

## 4. Verificação da edição

- Em uma árvore limpa da versão e ambiente virtual novo, o modo estrito recalculou os sete relatórios com hashes coincidentes. Sem originais, quatro foram recalculados e as três dependências externas ficaram explícitas. A tabela privada completa teve 160 linhas, além do cabeçalho.
- Passaram 75 testes da Matrix com os originais configurados, 30 da v1 e 35 da v2. As referências A, B e C da v1 e o pacote de 30 medições da campanha B da v2 foram reproduzidos.
- Em Chromium, o teste de interface percorreu os sete módulos, exportou o agregado, trocou métodos, amostras e cortes, ocultou e revelou a referência, conferiu o recálculo e retornou às campanhas. Foram exercitados WebGL 2 com originais e uma janela de 390 px com Canvas e dados agregados.
- O complemento de systemd passou na verificação de sintaxe com as unidades da v2. Não houve instalação em servidor dedicado. A revisão técnica automatizada ainda requer conferência científica humana.
