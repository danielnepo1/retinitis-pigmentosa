# RHO · quando a expressão de superfície e a sinalização divergem

**Em 34 substituições de rodopsina humana, 23 tinham tráfego composto de pelo menos 0,70. Nove dessas 23 apresentaram resposta inferior a 0,70 no ensaio de luz de Scott.** Essa observação contraria uma regra determinística de concordância entre os dois ensaios nesse painel selecionado. A relação não identifica sozinha uma falha de sinalização intrínseca à proteína na retina. O teste primário de Chen ainda está bloqueado.

[Critérios](PROTOCOLOS/RHO_CLINICA.md) · [Escalas](PROTOCOLOS/RHO_ESCALAS.md) · [Sensibilidades posteriores](PROTOCOLOS/SENSIBILIDADE_RHO.md) · [Pares de medidas](../../../resultados/fase5_ext/rho/pares.csv) · [Código](../../../scripts/fase5_ext/rho.py)

![Tráfego e ativação em 34 missense e desempenho em três recortes](../../../resultados/fase5_ext/rho/funcao.png)

## A fonte que permitiu um teste funcional

O [estudo de Scott em Genetics](https://pubmed.ncbi.nlm.nih.gov/30514708/) tem uma [Tabela S2 pública, CC BY 4.0](https://doi.org/10.25386/genetics.7414109.v1). É outra tabela, distinta do Dataset S02 de Chen e da biblioteca maior de [Scott 2024](https://pubmed.ncbi.nlm.nih.gov/38324225/). Conferimos os valores de ativação e intervalos de todas as 34 missense contra a S2.2 da [tese de Benjamin M. Scott, Toronto, 2018](https://hdl.handle.net/1807/102948). São as mesmas medições. Em paralelo, recuperamos outro painel selecionado, de colônias do capítulo 5 da tese. Ambos pertencem ao mesmo laboratório e plataforma. Chen, Liu e Chang também assinam Scott 2024. Não se presume independência dessas bibliotecas ou de suas versões.

**Painel dirigido.** Das 36 linhas de mutantes excluímos V81Δ e Q344−, mantendo ambas as substituições na posição 164. As colunas E e F contêm fluorescência bruta de mCherry no escuro e sob luz. A coluna G fornece a ativação sob luz após descontar o vetor e normalizar pelo WT de cada experimento. São nove colônias por mutante. O artigo descreve RHO humana com 9-cis-retinal e leitura via proteína G quimérica e transcrição em levedura. A ativação normalizada não é a subtração das duas médias brutas, uma medida de ganho visual, nem uma taxa de transducina purificada. A diferença em unidades arbitrárias fica como diagnóstico. Este painel não separa por completo a resposta ao ligante da própria quantidade de receptor.

**Colônias selecionadas.** Nas tabelas S5.2–5.5 (pp. 222–225 da tese, páginas 236–239 do PDF), há leituras de sinal em seis horas em três bibliotecas com diferentes seleções. Extração visual de números impressos, sem interpolação gráfica. Usamos somente entradas de colônias com uma missense anotada sem segunda troca, inclusive sinônima. Controles de plasmídeo P23H não contam como colônias selecionadas. Excluímos I256L e G106R por risco explícito de mistura. As 27 leituras restantes deram 24 combinações troca × tabela e 23 trocas após as medianas de G188E (quatro leituras) e M216T (duas tabelas). Em S5.4 a fonte anota atividade constitutiva para M216T e T92I. Sinal alto pode incorporar esse componente. Rodadas sucessivas de uma biblioteca não fornecem replicação biológica.

Dividimos o sinal pela mediana de controles WT de plasmídeo da própria tabela, sem estimar o denominador pelas colônias WT recuperadas pela seleção. O controle em S5.2 variou de 5,8 a 9,9. O recorte secundário desconta a mediana de vetor vazio do numerador e denominador. A queda de N15S abaixo do vetor produz um valor negativo nessa escala, mantido sem truncar. Não há IC por colônia. [Extração](../../../manifests/fase5_ext/rho_colonias.csv) · [Normalização](../../../resultados/fase5_ext/rho/normalizacao.csv)

**Tráfego e resposta farmacológica.** A matriz de [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) foi conferida pelo hash e cruzada por substituição humana em P08100 v250, sequência 1. T é o composto basal de ensaios em HEK293T. Todas as trocas elegíveis passaram a conferência da referência com os 6.612 valores da Fase 4. Os dados de [Roushar](https://pubmed.ncbi.nlm.nih.gov/35850308/) e [McKee](https://pubmed.ncbi.nlm.nih.gov/34756884/) são razões de superfície +9-cis/Apo em log₂. A coluna de YC-001 é a diferença para o veículo de Manian. São ensaios distintos, sem pareamento de exposição ou medida de sinalização antes e depois da droga. O resultado de [P23H com metformina em roedores](https://pubmed.ncbi.nlm.nih.gov/28065882/) ilustra a dissociação entre tráfego e degeneração. Não há estimativa de resposta funcional a YC-001 ou OCT-980.

## Concordância e discordância

| Painel | ρ de Spearman | Ambos <0,70 | T <0,70 e sinal ≥0,70 | T ≥0,70 e sinal <0,70 | Ambos ≥0,70 |
|---|---:|---:|---:|---:|---:|
| Dirigido | 0,677 | 10 | 1 | 9 | 14 |
| Colônias | 0,404 | 1 | 1 | 10 | 11 |
| Mesmas colônias, com fundo descontado | 0,374 | 2 | 0 | 10 | 11 |

O corte descritivo de 0,70 veio do protocolo histórico. Não define normalidade ou patogenicidade. Entre as nove trocas discordantes na direção principal, T4K, M39R, L125R, A164V e V345M continuam com T−1,96 EP ≥0,70 e limite superior do sinal abaixo de 0,70. Em M39R o primeiro limite é 0,7016, muito próximo do corte. R135G tem T de 0,721 e ativação de 0,01, mas a margem de T cruza o corte. D190N é o único caso na direção oposta no painel dirigido e tem ambas as margens atravessando o corte. A faixa de T assume aproximação normal e a coluna de IC de Scott é tratada como semiamplitude. A verificação posterior não controla multiplicidade e não remove diferenças de sistema. Nas colônias, os extremos dos WT dão de 9 a 12 casos na direção principal, ou 7 a 10 retirando as duas anotações de crescimento ruim. G188E muda de quadrante ao descontar o vetor. [Margens](../../../resultados/fase5_ext/rho/margens.csv) · [Escala](../../../resultados/fase5_ext/rho/escala.csv)

### Duas explicações que os dados ajudam a separar

- **A164V e A164E na mesma posição.** T é 0,976 e 0,062, respectivamente. O sinal de levedura em ambas está próximo do fundo (0,01 e 0,05). Em A164V, o próprio [estudo, figs. 7–8 e discussão](https://pmc.ncbi.nlm.nih.gov/articles/PMC6366926/) observou localização na membrana e recuperação de pigmento funcional em sistema mamífero. A tese também apresenta A164V com baixa razão na seleção de colônias. O padrão favorece testar dependência do hospedeiro, produção de pigmento e acoplamento. Não comprova que RHO na membrana humana seja inativa.
- **L125R.** T de 1,171, resposta normalizada de 0,42 e médias brutas de 3,49 no escuro e 3,14 sob luz. A média sob luz inclui sinal já presente no escuro. O artigo de Scott assinala esse ponto. [Stojanovic et al.](https://pubmed.ncbi.nlm.nih.gov/12871954/) implicam perturbação de interações entre hélices em L125R e A164V e ligação ao cromóforo. Trata-se de evidência mecanística de outro sistema, sem medida quantitativa pareada de estabilidade em todas as trocas. Não inferimos o estado basal de um bastonete pelo repórter.

## O tráfego reduz erro em novas posições?

Usamos a implementação da Fase 4. A média do treino é M0. O modelo T contém só o tráfego medido da própria variante. B usa identidade, química, região e posição. M3 acrescenta T a B. Ridge com penalização 1 e intercepto livre, padronização apenas no treino. MAE com peso igual por posição. O recorte de transferência treinou no dirigido e retirou das colônias as posições 15, 164 e 299 antes do teste. A escala e a seleção mudam entre painéis. As 20 posições são disjuntas, sem laboratório externo.

| Painel e partição | M0 | T | B | M3 | Ganho B−M3 e IC nominal de 95% |
|---|---:|---:|---:|---:|---:|
| Dirigido, 33 posições | 0,488 | 0,307 | 0,499 | 0,428 | +0,071 [−0,037 a +0,174] |
| Dirigido, 11 segmentos | 0,503 | 0,304 | 0,547 | 0,517 | +0,030 [−0,087 a +0,149] |
| Colônias, 23 posições | 0,266 | 0,281 | 0,399 | 0,421 | −0,023 [−0,095 a +0,035] |
| Colônias, 13 segmentos | 0,258 | 0,280 | 0,420 | 0,439 | −0,019 [−0,093 a +0,040] |
| Transferência, 20 posições | 0,269 | 0,277 | 0,492 | 0,449 | +0,043 [−0,119 a +0,194] |
| Transferência com fundo descontado | 0,288 | 0,327 | 0,521 | 0,496 | +0,026 [−0,132 a +0,175] |

**O critério de ganho incremental falhou.** O modelo T isolado melhorou frente à média no dirigido (+0,181, IC [0,090 a 0,265]), sem ganho demonstrado na transferência (−0,008 [−0,124 a +0,108]). M3 errou mais que a média na transferência. O excesso de descritores diante do número de posições e a faixa de resposta diferente podem explicar esse desempenho. Os intervalos usam 10 mil reamostragens pareadas de posições, previsões fixas e semente 4701. Com 2 mil reajustes posteriores no dirigido, as faixas foram [−0,094 a +0,258] para B−M3 e [+0,070 a +0,261] para M0−T. A análise é exploratória e condicionada à escolha das variantes. Não reclassifica o resultado histórico em superfície nem o teste Light.

[Desempenho](../../../resultados/fase5_ext/rho/desempenho.csv) · [Contrastes](../../../resultados/fase5_ext/rho/ganhos.csv) · [800 previsões](../../../resultados/fase5_ext/rho/predicoes.csv) · [Reajuste](../../../resultados/fase5_ext/rho/retreino.csv) · [Dados que faltam](PENDENCIAS_ACESSO.md)
