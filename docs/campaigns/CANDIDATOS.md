# Candidatos matemáticos em área isolada

**F1 · Teste sintético.** O agente procura aproximações para a resposta medida no cenário virtual. A proposta descreve a trajetória da simulação, com as premissas e o ruído já presentes nela. Nenhum resultado daqui valida um mecanismo biológico ou uma intervenção em pessoas. A revisão ocorre em separado.

## Objeto estimado

Cada ajuste usa uma linha de pesquisa e um mecanismo por vez. Em A, a observação é tráfego, em B é ATP e em C é o marcador glial. A observação sempre corresponde ao grupo cenário. O contrato de [propose](../../retina_campaigns/candidates.py) só aceita intensidade, instante, média observada e identificador de mecanismo. O ajuste não recebe estados ocultos. Em A o alvo do ajuste exploratório de trajetória difere da pergunta primária de sinalização do protocolo.

A intensidade sintética x varia de 0 a 0,5 em A e C ou de 0 a 1 em B. O tempo discreto é τ = 0, 1, 2, 3 ou 4. Mantemos apenas instantes presentes em todas as intensidades. Medidas repetidas de uma mesma coordenada fornecem uma média única. A ausência de três intensidades distintas ou de um instante pós-basal comum interrompe o ajuste. O campo `blocked` distingue abstenção sem modelo de um empate entre modelos avaliáveis.

## Gramática e escolha

A gramática só produz equações da forma **b(τ) + a · f(x) · g(τ/4)**. O texto da fórmula é uma descrição arredondada. O cálculo usa os coeficientes armazenados com precisão integral em `dsl`. As medidas são adimensionais, as expressões também.

1. O agente inicia com f e g identidade. Substitui um dos ramos por z² ou 2z/(1+z). Permite ainda 4z(1−z) no ramo temporal. Há cinco alternativas à raiz. Os interceptos por instante e a inclinação comum são estimados por mínimos quadrados após centrar os dados dentro de cada instante.
2. Somente a intensidade máxima observada fica reservada integralmente para pontuação, incluindo todos os tempos. Nenhuma de suas respostas segue para o ajuste. Dentro do treino, o agente omite uma intensidade inteira por vez, refaz os coeficientes e mede o erro absoluto médio. A perda interna acrescenta 0,001 por transformação extra. Seleciona a mutação de menor perda, com desempate pela ordem fixa da gramática. Com apenas duas intensidades de treino, fixa a saturação de x de antemão. A lista `trace` guarda as perdas e recusas.
3. O processo recusa inclinação sem variação identificável do preditor centrado (soma de quadrados abaixo de 10⁻¹²) e qualquer predição fora de [0, 1], com tolerância de arredondamento de 10⁻¹². A monotonicidade de f permite verificar ambos os extremos para cada τ. A sensibilidade reporta a diferença de resposta entre máximo e zero por instante.
4. A referência simples é a média do treino por instante. A mutação enfrenta também a raiz linear se disponível. Compare os erros absolutos médios das coordenadas reservadas. Superar a melhor referência por mais que a margem produz resultado exploratório. Perder por mais que a margem refuta o ganho neste teste. Os demais casos são inconclusivos. A margem computacional equivale a uma resolução do leitor sintético (0,001 u.a.) mais outra por transformação adicional. É uma regra de preferência por simplicidade sem interpretação inferencial. Os resíduos seguem a ordem crescente de intensidade e tempo.
5. O procedimento é determinístico. A semente acompanha a simulação de origem. A identidade inclui linha, mecanismo, representação matemática e hash das observações de treino. Uma nova semente com dados idênticos não torna a equação inédita. Para repetir a comparação, [predict](../../retina_campaigns/candidates.py) verifica gramática e identidade, aplica os coeficientes congelados e aceita somente instantes já cobertos.

**Limites.** O teste é interno e retrospectivo. A política de desenho deve ignorar o nível máximo reservado ao planejar novos pontos. As previsões podem reutilizar os mesmos fluxos de aleatoriedade entre condições. A reserva não constitui teste cego independente nem amostra clínica. A busca testa somente seis estruturas de baixa dimensão. As respostas não são extrapoladas para tempos contínuos. Os modelos descrevem sinais e não alteram o integrador, os balanços de massa ou os protocolos congelados.

## Isolamento e reprodução

O [executor](../../retina_campaigns/isolated.py) exige Linux com libseccomp.so.2. Cada ajuste e cada previsão iniciam outro interpretador Python em modo isolado, sem ambiente herdado, com descritores privados fechados. Após carregar os módulos confiáveis e antes de ler a solicitação, ele ativa limites de recursos, impede aquisição de privilégios e aplica uma lista mínima de chamadas de sistema. Confere na própria inicialização se abertura de arquivo e criação de socket recebem recusa. Somente a entrada, saída e descarte de erros do processo permanecem conectados. Não há avaliação de código enviado pelo usuário.

O limite de cada processo é de 128 MiB de espaço de endereçamento, dois segundos de CPU, quatro segundos reais, sem escrita de arquivos e até 128 KiB de entrada JSON. Se o isolamento falhar, a proposta fica bloqueada. Uma previsão solicitada diretamente falha de forma explícita. Nenhum cálculo é repetido sem o filtro. A verificação de identidade detecta alterações acidentais. A autorização de incorporação precisa ser verificada pelo registro de revisões.

Para conferir a gramática, a separação por intensidade, o descarte de campos privados, estabilidade, abstenções e falhas de isolamento, execute na raiz:

~~~sh
python -m unittest discover -s tests/campaigns -p test_candidates.py -v
~~~
