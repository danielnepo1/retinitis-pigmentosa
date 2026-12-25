# O que os dados conseguem distinguir?

## Resumo executivo

**O efeito mais informativo desta campanha aparece ao separar tecidos e desfechos.** Em camundongos Pde6b H620Q, o grupo com ablação de Vhl nos bastonetes teve resposta fotópica média maior em três idades. Aos 21 dias, material separado de retina e de EPR com coroide apresentou sinais opostos de marcação de 3PG. Mas a marcação de lactato não seguiu o mesmo padrão. A ligação entre o efeito elétrico e a troca de carbono continua **indeterminada**. Não se mediu passagem de lactato entre os tecidos.

A hipótese de perda de estabilidade do ecossistema é compatível com efeitos entre compartimentos neste modelo. Não se demonstrou dependência universal, instabilidade autossustentada, nem um primeiro evento comum. Alterações precoces nos cones do peixe sem EYS, a função preservada em camundongos F45L e as trajetórias divergentes sob perturbação de CNG são dificuldades concretas para uma cadeia obrigatória. O estudo de identificação mostra por que observar uma trajetória por mais tempo pode não escolher entre duas causas. Essa demonstração depende de equações assumidas.

Esta edição separa reanálise de dados publicados (F2), experiência de desenho (F1) e evidência da literatura. Não há nova replicação experimental independente, nova coorte, recomendação clínica ou prova de interrupção. Os sinais clínicos mencionados nas fichas pertencem aos trabalhos citados. Zero participantes clínicos foram adicionados. Sem reserva externa qualificada, F3 e F4 permanecem bloqueados.

## Registro de decisões

| ID | Nível | A favor | Contra | Falta | Resultado | PMID |
|---|---|---|---|---|---|---|
| P1 | F2 exploratória e literatura | O tráfego prevê parte do sinal em levedura. | Nove discordâncias em 23 trocas com tráfego alto. F220C forma dímeros em células. | S02 final de Chen, pigmento ativo, transducina e recuperação na mesma preparação. | INDETERMINADO. Ganho do escuro inclui zero. Transferência negativa preservada. | 30514708 42525778 34006992 36823167 42961938 |
| P2 | F2 exploratória e literatura | RPGR mutante tem menos PRCD relativo e discos basais anômalos. | Quantidade de discos abertos depende de entrada e duração. EYS afeta cones precocemente no peixe. | Séries de formação, fechamento, transporte e descarte por animal. | INDETERMINADO. O estoque isolado não identifica renovação. | 38773095 37991486 27737822 |
| P3 | F2 exploratória e literatura pré-clínica | O grupo com ablação de Vhl nos bastonetes tem ERG fotópico maior em três idades. | O oxigênio também modifica a função em outro modelo. Densidade e resposta podem divergir. | Função e mediadores por região, subtipo de cone e estágio. | INDETERMINADO. O contraste não reparte os efeitos entre três vias. | 39932789 25957687 36736930 41384792 |
| P4 | F2 exploratória e literatura pré-clínica | Em meio comum, a diferença de 3PG marcado tem sinais opostos nos tecidos. | Lactato marcado não repete a direção e a margem de sensibilidade é ampla. | Troca medida entre compartimentos intactos, oxidação e controles redox. | INDETERMINADO. A previsão uniforme falha nas médias. | 39932789 28901286 38739438 |
| P5 | F2 exploratória e literatura pré-clínica | Em rd1, alterar canais muda a degeneração apesar de cGMP elevado. | Em rd10, a fração TUNEL+ excede a marcada para cGMP somático no pico. | Sequência por célula, função antes e depois da retirada e destino. | INDETERMINADO. A simultaneidade obrigatória não se sustenta nas médias. | 25392995 21149284 35327647 25501597 23392176 |

## P1 · O que acrescenta o sinal basal?

Em [Scott, Tabela S2 v1](https://doi.org/10.25386/genetics.7414109.v1), a saída G desconta vetor e normaliza pelo WT no experimento. A entrada E mede fluorescência bruta no escuro, em unidades arbitrárias. Não é uma taxa de ativação espontânea em bastonetes. Conferimos D–H das 34 missense e o composto T na tabela de [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/). A previsão é da leitura sob luz, sem usar F nem F−E como preditor. Nove colônias por troca no artigo não são nove variantes.

| Posições retidas em blocos | Média | T | Escuro | T + escuro | Ganho contra T |
|---|---|---|---|---|---|
| Uma posição de cada vez, 33 | 0,4880 | 0,3075 | 0,3864 | 0,3003 | +0,0072 |
| Um segmento de cada vez, 11 | 0,5032 | 0,3038 | 0,3966 | 0,3006 | +0,0032 |
| Sem L125R, 32 posições | 0,4985 | 0,3027 | 0,3502 | 0,2807 | +0,0220 |

MAE em razão WT. IC nominal de 95% do ganho por posição **−0,0544 a +0,0574**, e sem L125R **−0,0435 a +0,0844**. Não inclui a incerteza do reajuste. Os dados não justificam preferir o preditor maior. A hipótese de quantidade ativa suficiente continua sem teste direto. Uma melhora no mesmo repórter poderia refletir fundo compartilhado. Mantivemos a [transferência negativa](../fase5/continuidade/RHO.md), MAE de 0,449 contra 0,269 em 20 posições. A [transferência de superfície McKee → Roushar](../matrix/RHO.md), recalculada na Matrix, piora de 0,3998 para 0,4213 ao adicionar YC-001 em 102 trocas. São medidas de superfície em log₂, não sinal sob luz.

**Contraexemplos ao mecanismo de organização obrigatório.** [Ploier](https://pubmed.ncbi.nlm.nih.gov/27694816/) descreveu reconstituição monomérica de F45L, V209M e F220C com ativação de transducina preservada. [Ensaios na membrana](https://pubmed.ncbi.nlm.nih.gov/30085663/) encontraram autoassociação e efeitos sutis de tráfego. Em [F220C, figura 3](https://pubmed.ncbi.nlm.nih.gov/34006992/), FRET em células HEK293T favorece associação, embora a conformação possa diferir. Não vincular esse resultado à linha **F220L** de Scott. Na S2, F45L e V209M têm sinal normalizado de 0,93 e 0,80, com T de 1,103 e 0,954. A coluna I cita 1 para ambas em construções bovinas com N2C/D282C. Outras linhas misturam extração gráfica, espécies e até ERG. Essa coluna não fornece uma segunda série uniforme de transducina humana.

Em [F45L, figuras 2–4 e adaptação](https://pubmed.ncbi.nlm.nih.gov/36823167/), respostas de bastonetes e recuperação no escuro foram comparáveis às WT, sem degeneração marcada até nove meses, embora haja diferenças locais precoces de espessura. O estudo não mede dimerização nativa. A própria atribuição de patogenicidade requer cautela. [K296E](https://pubmed.ncbi.nlm.nih.gov/40667763/) ilustra dependência da espécie na agregação. [P347L e L125R](https://pubmed.ncbi.nlm.nih.gov/42411866/) diferem em endocitose e metabolismo apesar de inflamação semelhante. Isso torna arriscado interpretar inflamação comum como explicação da diferença de gravidade.

## P2 · Um segmento curto não identifica sua taxa de perda

O [suplemento de Megaw](ESTRUTURA.md) mostra PRCD/α-tubulina de 0,851 ± 0,097 no WT e 0,451 ± 0,086 no mutante Rpgr, média ± DP de três animais por grupo. A razão mutante/WT é **0,530**, com faixa 0,472–0,564 ao omitir um animal por vez. É uma leitura de lisado. O número de colunas mutantes de comprimento na mesma folha diverge da legenda, o que impede reproduzir a comparação publicada sem decisão arbitrária.

Sob equilíbrio local, dobrar o estoque médio de discos abertos de aproximadamente 7 para 14 em Rom1−/− pode refletir o dobro da entrada ou da duração, ou uma combinação. O jacobiano nos logaritmos tem uma linha [1, 1], posto um para dois parâmetros. Sem equilíbrio, a contagem é ainda menos restritiva. Em **Tmem138**, comparador de método, a marca basal avançou cerca de 0,52 µm/dia menos no mutante. Não transferimos essa taxa para PRPH2, RPGR ou EYS. [Dados, métodos, espécies e discrepâncias](ESTRUTURA.md).

## P3 · A resposta fotópica muda, mas o mediador permanece aberto

[Caruso et al.](https://pubmed.ncbi.nlm.nih.gov/39932789/), [valores das figuras 1 e 4](https://www.jci.org/articles/view/185796/sd/3). Comparação de grupos com a variante Pde6b mantida. Primeiro controle e depois ablação de Vhl em bastonetes. Na legenda da figura 1D cada camundongo contribui com a média dos dois olhos.

| Semanas | n por braço no ERG | ERG fotópico médio em µV | Diferença em µV e IC nominal 95% | Diferença de ERG dos bastonetes em µV | Diferença de espessura ONL em µm |
|---|---|---|---|---|---|
| 4 | 8 e 8 | 180,1 e 220,9 | +40,8 [7,9 a 73,7] | +43,0 | +8,1 |
| 6 | 8 e 8 | 83,9 e 144,3 | +60,4 [22,1 a 98,7] | +29,2 | +11,0 |
| 8 | 6 e 8 | 42,9 e 92,4 | +49,5 [5,6 a 93,3] | +12,0 | +5,4 |

Os IC de Welch são por idade, sem ajuste simultâneo. Em verificação exploratória da revisão, corrigindo apenas os três contrastes fotópicos por Bonferroni, os IC de 98,33% são [−1,85 a 83,44], [11,83 a 108,91] e [−6,45 a 105,40] µV. Só o de seis semanas exclui zero. A ONL é a média de 12 distâncias por coluna, com 5/7, 6/5 e 5/7 colunas. Não há chave para juntar ERG e ONL ou afirmar independência entre idades. O controle figura como “Uninjected” na planilha e recebe injeção simulada nos métodos. A comparação não separa a indução por tamoxifeno dos efeitos da ablação. O ERG fotópico inclui transmissão interna. As médias menores nas idades avançadas em ambos os braços desaconselham inferir interrupção. A perturbação começa antes da degeneração maciça. Alterar preservação primária dos bastonetes também altera o contexto dos cones. [Oxigênio, RdCVF, micróglia e contraprovas em outros modelos](CONES_TRANSICAO.md).

## P4 · Uma assinatura metabólica uniforme falha

A figura 4 de Caruso usa glicose marcada. Nas preparações ex vivo aos 21 dias, a tabela abaixo dá diferenças de quantidade de isotopólogo m+3 em pmol/µg de proteína. A operação é grupo com Vhl removido nos bastonetes menos controle. São medidas destrutivas em tempos curtos. Não se calculou uma velocidade dividindo o valor pelo tempo.

| Intermediário | Retina 30 s | EPR/coroide 30 s | Retina 90 s | EPR/coroide 90 s |
|---|---|---|---|---|
| 3-fosfoglicerato | +0,125 | −1,026 | +0,080 | −0,854 |
| Piruvato | +0,058 | −1,144 | −0,507 | −0,951 |
| Lactato | +0,627 | +3,038 | −8,970 | +3,135 |

Apenas três dos seis pares têm a direção retina positiva e EPR negativo. Nenhum mantém os dois sinais ao deslocar as médias em um DP contra essa previsão. Essa conta usa as colunas **STDV** do XLSX, distintas das barras descritas como EPM na figura. A legenda informa n=4 na retina e n≥4 no EPR/coroide. Os seis pares compartilham a preparação e não são seis experimentos independentes. Um efeito muito menor pode estar presente. A previsão uniforme é mais forte que a proposta dos autores.

O achado em tecidos separados é compatível com uma mudança que persiste após a separação, com diferenças de composição ou de consumo. Aumento do estoque marcado pode decorrer de maior formação ou menor remoção. No balanço simplificado dL/dt = entrada − saída, somar a mesma taxa aos dois termos conserva a trajetória inteira. O posto é um para duas taxas. Não foi observado transporte bidirecional simultâneo. A [experiência com EPR humano](https://pubmed.ncbi.nlm.nih.gov/28901286/) apoia economia de glicose por lactato em cultura. A intervenção específica em HIF2A no EPR de Caruso, figuras 5–6, não reproduziu uma mudança glicolítica ampla. Isso limita a extensão dessa rota a qualquer perturbação do EPR.

Mantemos os [negativos do eixo de energia](../fase5/continuidade/ENERGIA.md). A proporcionalidade por glicose piorou o erro de ATP em 0,330 na escala de picos em P4 (dia pós-natal 4 de outro estudo). A relação NAD+/ATP dependeu da escala e da condição. ATP tecidual não superou a constante ao prever Arr3 nas quatro condições. RNA não mede fluxo e o [sensor ATeam](../matrix/ENERGIA.md) em ns não mede concentração absoluta sem calibração.

## P5 · Uma via pode preceder a lesão sem aparecer junto dela

Para uma população bem definida, se toda célula TUNEL+ devesse ser também positiva para o marcador M **no mesmo instante**, sua fração não poderia exceder a de M. A [tabela S2](https://doi.org/10.1371/journal.pone.0112142.s005) permite testar essa restrição apenas nas médias de amostras distintas. As frações não são probabilidades populacionais conhecidas. Não inferimos quantas células reais têm marcação dupla.

Em rd10 P18, TUNEL de 8,93% e cGMP somático de 2,61% diferem em **6,32 pontos percentuais**. Mesmo reduzindo TUNEL em dois EPM e aumentando cGMP em dois EPM, restam 2,98 pontos. Esse cenário deixa excessos positivos em quatro dos dez modelos para cGMP e três para calpaína. Não é um intervalo de confiança. Nenhum corte foi escolhido para classificar viabilidade.

**Sensibilidade exploratória acrescentada na revisão.** Com arredondamento a centésimos, o erro máximo nessa diferença é (1+2+1+2) × 0,005 = 0,030 ponto. Os excessos de 0,01 em Cngb1 para cGMP e cpfl1 para calpaína não resistem. Permanecem rd10, Rho KO e Rpe65 KO para cGMP e Cnga3 e Rpe65 KO para calpaína. Em Rpe65 a idade diverge entre texto e tabela. Mesmo excluindo esse modelo, os exemplos restantes impedem aceitar a regra exata para as médias. Sensibilidade de detecção, duração das marcações e seleção pelo pico podem produzir esses desencontros.

**Verificação ortogonal encontrada na revisão.** Em rd1 as médias de cGMP e TUNEL da S2, 11,92% e 5,23%, permitem tanto inclusão completa como nenhuma sobreposição. Em [Sahaboglu et al., figuras 1a e 2a](https://pubmed.ncbi.nlm.nih.gov/23392176/), as duas frações atingiram o pico em P13, mas a dupla marcação não mostrou colocalização aparente. A primeira diferença estatisticamente detectada frente ao WT apareceu em P8 para cGMP e P11 para TUNEL. O estudo relata ainda ausência de agrupamento espacial evidente, compatível com componente autônomo em rd1. Os picos observados por dia também devem ser distinguidos dos centros estimados por curvas gaussianas da tabela 2 (11,91 e 13,16 dias). Esses dados confrontam a tese de simultaneidade melhor que outra curva de médias. A ordem de detecção não estabelece a ordem em cada célula, e os tempos inferidos por modelo não são seguimento individual. Há ligação bibliográfica com a série de Arango, sem atribuição de replicação independente.

Em [rd1 com CNG alterado](https://pubmed.ncbi.nlm.nih.gov/21149284/) há cGMP elevado com degeneração retardada. A [dependência aparente de PARP](https://pubmed.ncbi.nlm.nih.gov/35327647/) muda nesse contexto. [Eventos lisossômicos e casos de reativação](CONES_TRANSICAO.md) não oferecem, nas mesmas células, uma série conjunta antes e após a primeira perda elétrica. Não se determinou a ordem entre todas as vias nem a última janela de reversão.

## F1 · Como separar explicações indistinguíveis

O [modelo reduzido](../../retina_origins/design.py) é um exercício de identificação estrutural. Todos os valores de estado são frações sintéticas em [0,1], um passo de 1 τ e três perfis artificiais WT, G1 e G2 sem correspondência alélica. A [configuração](../../manifests/origins/desenho.json) declara a perturbação de bastonetes x por tempo, a reserva r, o ganho 0,5 e as frações de perda 0,25 e 0,2 por passo. Não são estimativas biológicas.

- A perda de suporte z acompanha x ou é anulada em t=2 e 3 na intervenção idealizada. A disfunção d = (1−r)(a x + b z) separa dano direto (a) de mediado (b), com a+b ≤ 1. A função relativa é 1−d.
- Estrutura S e fração celular N começam em 1. S seguinte = S(1−0,25 d) e N seguinte = N[1−0,2(1−S)]. Ambas usam o estado anterior. Os rótulos indicam ausência de carga, compensação integral, disfunção ou perda celular já ocorrida. A irreversibilidade de N é uma suposição deste controle, sem limiar aplicado aos dados P5.
- Comparando (a,b) = (0,5 e 0) e (0 e 0,5), todas as trajetórias observáveis coincidem sem intervenção. As sensibilidades da disfunção são (1−r)[x,z]. Posto 1, resultado **INDETERMINADO**, mesmo incluindo G2. Fixar z separadamente dá posto 2, diferenças máximas de função de 0,30 e 0,10 u.a. em G1 e G2. Isso pressupõe manipulação seletiva perfeita, entradas conhecidas e ausência de ruído. O posto só se refere aos dois ganhos.

**Controle cego da Matrix v4.** Em outra experiência F1, o Cientista executou a [regra registrada](PROTOCOLOS.md) com 96 animais simulados em seis lotes. Os 12 controles de calibração passaram. O marcador glial subiu em todos os lotes, de +0,354 a +0,409 u.a. O efeito sobre tráfego foi −0,00104 u.a., IC nominal de 95% [−0,02396 a +0,02279]. A referência zero teve MAE de 0,02054 ante 0,02465 do efeito estimado em outros lotes. A v4 classificou a previsão de +0,08 como REFUTADO. A bancada não contém essa ligação cruzada. O controle verifica a capacidade de rejeitar uma magnitude sob o nulo, sem medir potência contra uma ligação real. Não houve seleção de sementes nem alteração dos quatro estudos históricos.

## Próximas observações, por ganho de informação esperado

1. **P4 com P3.** Priorizar uma série pareada em interface retina–EPR intacta com direção de transporte, consumo e exportação distinguíveis, resposta de cones e O₂. Manter um comparador dissociado. Se o efeito elétrico persistir sem alteração de troca e sob entrega verificada, a mediação obrigatória perde suporte. Essa medição resolve uma ambiguidade matemática e pode aproveitar o mesmo conjunto de animais.
2. **P1.** Conferir a S02 final de Chen quando autorizada e aplicar o contrato original intacto. Em painel ortogonal, comparar A164V, L125R, F45L e WT com pigmento ativo igualado, resposta por molécula e recuperação após o primeiro estímulo. Dissociação restrita ao hospedeiro enfraquece a hipótese de defeito intrínseco.
3. **P5.** Seguir células com leitura de função prévia, marcadores e recuperação após retirada em dois genótipos. Um pulso precoce ausente no pico é uma alternativa à dispensa da via.
4. **P2.** Vincular incorporação e saída dos discos à depuração por animal em idade e hora de luz controladas. Obter o mapeamento das colunas de comprimento antes de reproduzir o teste de RPGR.
5. **P3.** Distinguir queda de uso de carbono, hiperóxia e remoção de células viáveis por subtipo e região sob densidade de bastonetes comparável. Atribuir prioridade à via cuja alteração seletiva mude função antes de mudar contagens.

[Reprodução e licenças](REPRODUZIR.md) · [Gates e revisão](AUDITORIA.md) · [Banco](PERGUNTAS.md) · [Mapa](MAPA_CAUSAL.md) · [Resultados numéricos](../../manifests/origins/resultados.json)
