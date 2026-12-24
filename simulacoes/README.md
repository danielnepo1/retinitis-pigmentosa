# Fase 3 · Quais perguntas merecem o próximo teste?

**Nenhuma das dez hipóteses demonstrou uma cura duradoura da retinose pigmentar.** O modelo permite identificar o que precisaria ser verdade para cada hipótese produzir um ganho. A ordem abaixo é de investigação, restrita às [dez perguntas do projeto](../hipoteses/README.md), e depende de como tratamos as lacunas.

## Três decisões diferentes

| Objetivo | Ordem provisória de pesquisa | O que faria diferença |
|---|---|---|
| Agir sobre a causa molecular | H05, H04 | A H05 aborda o RNA de **USH2A** no subgrupo elegível do éxon 13. A H04 busca recuperar proteína funcional em algumas alterações de **RHO**. Ambas deixam o DNA alterado. A correção genética permanente segue sem candidato demonstrado neste conjunto. |
| Preservar função | H05 em primeiro, H01 em segundo, H03 e H04 empatadas em terceiro, depois H06, H07 e H02 | Para o subgrupo de H05, a prioridade é testar duração e função. Para uma estratégia que possa alcançar vários genótipos com cones viáveis, priorizamos **H01**. H02 é uma pergunta sobre mecanismo e estratificação. |
| Recuperar função após perda avançada | H10, H09, H08 | **H10** busca função assistida no circuito remanescente. Para reposição de fotorreceptores, **H09** vem antes de H08. A prova decisiva é uma resposta espacial atribuível às células novas. |

**Como a decisão muda.** Com 100 mil conjuntos de pesos e atribuindo o mesmo valor desconhecido de duração e segurança a todas as propostas, H05 liderou a preservação em 65,5% dos conjuntos e H01 em 34,5%. Na recuperação, H10 liderou sempre sob essa igualdade por receber maior nota de evidência funcional e notas iguais ou superiores nas demais dimensões conhecidas. Quando se permite que duração e segurança difiram, nenhum primeiro lugar fica garantido. Essas frequências medem a sensibilidade da classificação a escolhas editoriais. Não estimamos probabilidades de tratamento ou cura.

[Prioridades e intervalos](prioridades.csv) · [Notas, motivos e PMIDs](criterios.csv) · [Métodos e reprodução](METODO.md)

## Quanto o resultado depende das suposições?

O modelo compara o mesmo estado inicial com e sem uma mudança hipotética. O índice de 0 a 100 representa sinal funcional simulado. Não há conversão validada para acuidade, visão cotidiana ou quantidade de células humanas. Cada linha mostra a mediana da diferença em pontos do índice após **cinco anos**. Os colchetes cobrem os 95% centrais dos cenários, sem significado de intervalo clínico. Valores positivos indicam maior sinal que no braço simulado sem ação. Ganhar em relação a esse braço ainda pode significar perder função em relação ao início.

| Hipótese | Ação persistente [P2,5 a P97,5] | Ação transitória | Com custo adicional | Incerteza dominante para o próximo estudo |
|---|---:|---:|---:|---|
| H01 · energia | +1,28 [0,15 a 4,87] | +0,59 | −2,01 | Glicose e lactato podem substituir um ao outro? |
| H02 · glia | ≈0 [−0,80 a 0,82] | ≈0 | −3,27 | A resposta é protetora ou acompanha dano e mudança de composição? |
| H03 · NAD | +0,36 [0,01 a 3,06] | +0,17 | −2,78 | A alteração de atividade enzimática precede a perda dos cones? |
| H04 · rodopsina | ≈0 [−0,20 a 0,23] | ≈0 | −3,27 | Qual a estabilidade após chegar à membrana? |
| H05 · RNA | +0,23 [0,003 a 2,29] | +0,12 | −2,91 | Que fração de RNA processado gera proteína durável e funcional? |
| H06 · ferro | ≈0 [−1,50 a 1,63] | ≈0 | −3,28 | Quando o ferro muda a direção da resposta no epitélio? |
| H07 · canais | +0,03 [0,0004 a 0,29] | +0,02 | −3,22 | O canal CNG preserva a ligação com a via de PARP? |
| H08 · glia e reposição | +1,93 [0,0002 a 11,55] | +0,33 | +1,37 | Há conexões novas e manutenção do suporte glial? |
| H09 · enxerto | +4,09 [0,08 a 21,12] | +0,72 | +3,33 | Sobrevida do enxerto resulta em sinal integrado? |
| H10 · visão assistida | +3,06 [0,06 a 16,35] | +0,54 | +2,41 | A tarefa melhora depois de controlar o treinamento e a luz? |

H01 a H07 usam o estágio intermediário. H08 a H10 usam o avançado. A comparação entre esses blocos seria enganosa. Mesmo dentro de um bloco, o tamanho do ganho depende do mecanismo matemático escolhido. H09 e H10 recebem um novo componente de sinal por construção. H01 e H03 só retardam parte da perda. Em H02, H04 e H06 o quase zero decorre em grande parte de admitir **por hipótese** respostas favoráveis e desfavoráveis simétricas. A simulação não constatou ausência de efeito.

A ação transitória perde metade da amplitude em dois anos. O cenário com custo aplica perda adicional contínua de 0,02 por ano no circuito por componente. São testes de estresse arbitrários. Em H01, a margem mediana até anular o ganho simulado aos cinco anos é de apenas 0,0073 por ano. O resultado justifica investigar efeitos adversos pequenos e cumulativos.

[720 cenários resumidos](cenarios.csv) · [Sensibilidade dos parâmetros](sensibilidade.csv) · [Outras equações e passos de tempo](alternativas.csv)

### A questão que mais muda a interpretação de H01

Se basta um entre dois substratos energéticos para suprir parte da demanda, o ganho mediano acima é 1,28 ponto. Se os dois forem necessários simultaneamente, cai para 0,27. Se o componente ligado a NAD for independente do suporte energético simulado, cai para 0,59. A relação funcional entre essas vias merece verificação antes de priorizar uma combinação.

### Cinco pares de mecanismos

Comparamos o ganho conjunto com a soma dos ganhos isolados no **mesmo sorteio de parâmetros**. No cenário persistente de cinco anos, os resultados em pontos foram os seguintes.

| Par | Ganho conjunto mediano | Desvio mediano da soma | Interpretação |
|---|---:|---:|---|
| H01 + H03 | +1,69 | −0,073 | Parte do mesmo estresse é aliviada duas vezes na soma simples. A interação passa a +0,005 sob independência do componente NAD. |
| H01 + H05 | +1,75 | +0,0001 | Desvio muito pequeno. Só faria sentido no subgrupo de H05 com reserva celular. |
| H01 + H06 | +1,35 | ≈0 | A resposta ao ferro pode reduzir o ganho. |
| H02 + H08 | +2,11 | ≈0 | O custo para a glia gera resultados nas duas direções. |
| H09 + H10 | +8,41 | −0,190 | As duas fontes competem pelo mesmo espaço de sinal. Remover essa sobreposição leva a desvio mediano zero. |

Primeiros quatro pares em estágio intermediário, último em estágio avançado. A mediana de diferenças pode divergir da diferença entre medianas. Os desvios são propriedades das equações. Não demonstram interação biológica nem autorizam combinações de intervenções. [240 comparações](interacoes.csv)

## O que os dados observados permitem testar

**H02 · Uma explicação simples para CLRN1 e STAT3.** Misturamos matematicamente RNA de duas classes celulares dos [atlas saudáveis](../expressao-genica/README.md), variando somente a participação da glia. Na referência GSE148077 de glia de Müller e bastonetes, uma mudança suficiente para reproduzir as razões brutas de CLRN1 permitiria, no máximo, **+2,6% em STAT3** no conjunto dos quatro contrastes primários. As razões observadas de STAT3 nos organoides indicam aumentos de **15% a 54%**. Em GSE137537, a mistura de macroglia e bastonetes prevê diminuição. Contudo, trocar bastonetes por ganglionares nesse segundo atlas permite reproduzir os quatro pares de razões. Logo, a explicação por composição depende das classes e da referência. Organoides em maturação diferem de retinas adultas. O teste não demonstra ativação da via nem relação causal entre os genes. [64 cenários de mistura](misturas.csv)

**H04 · O tráfego deixa uma lacuna.** De 115 substituições anotadas como patogênicas no recorte da [tabela de Manian e colegas](https://pubmed.ncbi.nlm.nih.gov/42525778/), 75 ficaram abaixo do corte experimental de 0,70 no escore composto. Entre essas, 44 receberam a marca de significância do ensaio de resposta a YC-001. Ao usar a distribuição de mudanças de tráfego dessas 75, o sinal mediano passou de −0,029 a +0,030 ponto entre as suposições de menor e maior estabilidade. A mudança de direção é imposta pela equação. O experimento de tráfego isolado não determina de que lado fica uma variante. Em [outro estudo](https://pubmed.ncbi.nlm.nih.gov/28065882/), melhor transporte de P23H coexistiu com instabilidade e piora. [Frequências agregadas](rho_frequencias.csv) · [Sensibilidade por corte](rho_cenarios.csv)

**H05 · Uma meta mensurável.** Aplicamos uma curva exponencial às taxas anuais de [RUSH2A](https://pubmed.ncbi.nlm.nih.gov/40157442/), em pessoas com alterações em USH2A de diferentes tipos. Para conservar cinco pontos a mais em quatro anos numa escala com início em 100, seria necessária uma redução mediana de 19,2% na taxa contínua de perda do volume total do campo visual. Para o volume central, 23,9%. Para o periférico, 14,7%. São limiares dependentes da medida. A meta é ilustrativa e o estudo não testou a eficácia de corrigir RNA ou o efeito específico do éxon 13. [17 taxas de origem](taxas.csv) · [85 projeções](projecoes.csv)

**H09 e H10 · A precisão continua limitada.** Em [dois receptores de enxerto](https://pubmed.ncbi.nlm.nih.gov/38065067/), ambos apresentaram enxerto estável durante dois anos. O intervalo binomial exato de 95% vai de 15,8% a 100%. Em [PIONEER](https://pubmed.ncbi.nlm.nih.gov/42842903/), sete de dez participantes tiveram aumento de sensibilidade à luz com o dispositivo, intervalo de 34,8% a 93,3%. Nove relataram eventos adversos oculares. O número reduzido de participantes e a ausência de controle limitam inferências sobre segurança e benefício. [Séries clínicas](series.csv) · [Contrastes de controle](controles.csv)

## Uso e limites

A simulação principal tem parâmetros exploratórios. Os cálculos com dados de origem identificada, incluindo os limiares baseados em taxas publicadas, estão em análises separadas. Os dados não identificam os parâmetros individuais necessários para validar a cadeia causal completa. Nenhuma projeção fornece prognóstico individual, prescrição ou indicação de uso. O [método completo](METODO.md) documenta as suposições, as origens e a forma de reproduzir os resultados.
