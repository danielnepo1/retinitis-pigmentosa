# Matrix · Retina em corte

A Matrix ajuda a localizar o tecido em discussão ao consultar uma campanha. O corte representa a organização das camadas e tem finalidade didática. A disposição das células, suas proporções e os contatos entre fibras são ilustrações. A semente do desenho é fixa e independente das sementes das simulações.

## Como explorar

Na posição inicial, a base azul representa o epitélio pigmentar da retina (EPR). Os bastonetes em ciano e os cones em âmbar têm os segmentos externos voltados para o EPR. A glia de Müller em verde atravessa o tecido. As células e fibras em lavanda representam parte do circuito neural da face interna.

- Para girar, arraste ou use as setas com o foco no desenho. Para aproximar e afastar, use a roda do mouse, a pinça ou as teclas `+` e `-`. A tecla `Home` restaura a câmera.
- Selecione uma célula ou sua legenda para focar a camada correspondente. Em telas estreitas e ângulos de observação muito inclinados, as legendas saem do desenho para liberar a visão.
- O controle de corte remove fileiras em profundidade, de seis até uma. A operação não modifica os resultados, a espessura do tecido nem o número de amostras.

## O que os números indicam

As duas leituras de IDUA são as [medianas de expressão regional](EVIDENCIAS.md#mapa-de-idua) do EPR saudável, em contagens por milhão (CPM). A área de cada região e a variação entre células não estão disponíveis no agregado. Os números ficam separados da geometria para preservar essa distinção. Um valor ausente aparece como “Ausente”. Zero permanece zero.

O tempo selecionado pelo painel identifica a etapa da simulação. As medições regionais são estáticas. Mudar o tempo não altera a anatomia nem interpola as medianas. As cores identificam estruturas e não medem atividade, sobrevida, regeneração ou visão. Nenhum resultado dessa figura permite prever a resposta clínica individual.

## Integração e reprodução

[O módulo](../../retina_campaigns/web/matrix.js) exporta `createRetina(container, onSelect)`. O elemento precisa ter largura e altura definidas. O callback informa a chave da camada selecionada. O painel é responsável por aplicar a seleção.

| Operação | Comportamento |
|---|---|
| `set({layer, cut, time, values})` | Atualização parcial. As camadas aceitas são `all`, `rpe`, `rods`, `cones`, `glia` e `neural`. A profundidade varia de 0 a 1 e a etapa de 0 a 4. |
| `values` | Com `null`, oculta as medições. Um objeto com `macula` e `temporal` fornece os dois valores, cada qual numérico ou nulo. |
| `reset()` | Restaura orientação e zoom, preservando a seleção e os dados. |
| `dispose()` | Libera recursos gráficos, cancela o redesenho e remove o visualizador. |

A cena usa WebGL 2 com [Three.js 0.169.0](https://www.npmjs.com/package/three/v/0.169.0) distribuído localmente sob [licença MIT](../../retina_campaigns/web/three-LICENSE.txt). Sem WebGL 2, o corte 2D usa os mesmos perfis anatômicos projetados em Canvas e mantém seleção, rotação, profundidade e zoom. Nenhum recurso externo é carregado pelo módulo.

Para uma verificação manual, abra a página no Chromium, selecione cones, leve o corte ao extremo e volte ao início com a câmera. Confira uma leitura nula e outra igual a zero. Repita com WebGL desativado e largura de 355 pixels. A versão alternativa indica “Corte 2D” na tela.
