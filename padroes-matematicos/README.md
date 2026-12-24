# Padrões nas variantes de 96 genes

**O sinal mais claro foi a combinação de localização e tipo de troca de aminoácido.** A distribuição das variantes classificadas difere daquela das variantes raras de referência. A análise não identificou uma periodicidade confiável, um relógio de mutações ou uma assinatura geral do ritmo de tradução. Os registros descrevem pessoas e famílias diferentes. Ordenar as posições na proteína não revela a ordem em que as mutações surgiram.

[Protocolo anterior às comparações](protocolo.md) · [Atlas e filtros](../atlas-mutacional/README.md) · [Cruzamentos com experimentos](../descobertas/README.md) · [Testes principais](dna/testes.csv) · [Pares](dna/pares.csv)

## 1. Quais mudanças se repetem?

Comparamos 480 pares em 46 genes. Cada par contém uma variante de RP do recorte estrito e uma troca rara do mesmo gene no gnomAD. Uma distância de Grantham maior indica maior diferença química entre os dois aminoácidos da substituição.

| Medida | RP | Referência | Diferença com intervalo de 95% por gene | q |
|---|---:|---:|---:|---:|
| Distância de Grantham | 101,81 | 79,84 | +21,97 [16,96 a 26,97] | 0,000085 |
| Mudança de classe de carga | 50,0% | 36,0% | +13,96 pontos percentuais [6,46 a 22,25] | 0,000085 |
| Diferença absoluta de hidropatia | 3,29 | 2,67 | +0,62 [0,45 a 0,85] | 0,000085 |
| Envolve cisteína | 18,33% | 8,96% | +9,38 pontos percentuais [3,91 a 13,82] | 0,000146 |

A diferença de Grantham foi +24,17 nos 182 pares de **RHO, USH2A e EYS** e +20,63 nos 298 pares dos **43 genes reservados**. A carga e a hidropatia também passaram pelo ajuste nos dois grupos. Para cisteína, q foi 0,05077 no primeiro grupo e 0,000714 no segundo. Um mesmo laboratório ou critério de interpretação pode estar presente nos dois grupos. Essa separação é uma verificação interna.

**Independência dos controles.** A direção dos quatro efeitos permaneceu positiva em [500 novos pareamentos](dna/repareamento.md). A diferença de Grantham foi +18,05, +15,33 e +16,76 ao exigir o mesmo contexto de 3, 5 e 7 bases, respectivamente. Com sete bases sobraram apenas 50 pares e q foi 0,122. Com 199 controles benignos do ClinVar, a diferença foi +33,35. Ao fixar também o aminoácido original e a posição da base no códon, ficou em −0,91, q = 0,690. Esse último controle praticamente determina a troca química em muitos códons. O sinal depende da composição das posições atingidas e não permite inferir uma propriedade independente da sequência. [Todos os painéis](dna/sensibilidade.csv)

Há risco de circularidade. A própria classificação clínica pode incorporar conhecimento sobre conservação e gravidade da substituição. O gnomAD inclui portadores e pode conter variantes patogênicas ainda sem classificação. Não inferimos que mutações quimicamente drásticas surjam com mais frequência, que sejam específicas de RP ou que um indivíduo tenha determinado diagnóstico.

## 2. As posições se agrupam ou obedecem a ciclos?

Oito genes tiveram pelo menos dez pares. Testamos separadamente a distância entre posições consecutivas, a maior diferença em janelas e a maior diferença de potência espectral. A tabela mostra valores q já ajustados. A coluna de janela indica onde a diferença foi máxima, inclusive quando inconclusiva.

| Gene | Pares | q de espaçamento | Janela | q de janela | q de periodicidade |
|---|---:|---:|---:|---:|---:|
| USH2A | 101 | 0,00208 | 0–10% | 0,204 | 0,616 |
| RHO | 59 | 0,00023 | 45–55% | 0,011 | 0,05077 |
| CRB1 | 54 | 0,258 | 80–100% | 0,248 | 0,261 |
| ABCA4 | 52 | 0,271 | 0–20% | 0,616 | 0,336 |
| EYS | 22 | 0,00506 | 85–95% | 0,114 | 0,401 |
| PRPH2 | 22 | 0,00023 | 40–60% | 0,019 | 0,267 |
| NR2E3 | 11 | 0,602 | 75–85% | 0,720 | 0,588 |
| PDE6B | 10 | 0,230 | 60–80% | 0,220 | 0,380 |

**Espaçamento.** EYS, USH2A, RHO e PRPH2 tiveram lacunas menores na escala logarítmica que seus pares. Em RHO, 59 alelos atingiram 40 posições. Empates aumentam a concentração. Ao usar posições uniformes ou sortear entre todas as missense possíveis, os oito genes parecem agrupados. Essas referências simples ignoram seleção e cobertura. A comparação pareada restringiu o resultado a quatro genes. [Estatísticas por gene](dna/espaco.csv) · [Referências simples](dna/nulos.csv)

**Ciclo aparente em RHO.** A varredura de 2 a 40 resíduos encontrou seu maior pico no limite superior, q = 0,05077. Ao ampliar até 80, o máximo mudou para 55. Contando cada posição uma só vez, o p da busca até 80 foi 0,343. Em um ensaio de tráfego com 348 posições, o p foi 0,065. Depois de excluir as posições dos dois grupos, havia 256 posições para confrontar a fase prevista do ciclo com o ensaio. As correlações foram 0,093 e 0,120 para 40 e 55, respectivamente, ambas com q acima de 0,32. A previsão falhou. Um teste dirigido só ao pico escolhido com os próprios dados seria otimista. [Varreduras](dna/rho_espectro.csv) · [Previsão em posições separadas](dna/rho_fase.csv)

As verificações adicionais de RHO são exploratórias. Para posições únicas, mantivemos as compartilhadas e redistribuímos as demais preservando os totais. Para o mapa funcional, permutamos o tráfego médio após retirar a média por classe topológica. Para a fase, projetamos as posições sobre a diferença dos vetores de fase dos grupos e testamos a correlação com perda de tráfego, com rotações circulares dentro de cada segmento e 100 mil repetições. A revisão das [bordas de éxons](../atlas-mutacional/bordas.csv) alterou os controles, por isso todas as estimativas aqui usam os pares corrigidos.

## 3. O que aconteceu com as cinco hipóteses matemáticas?

| Questão | Teste realizado | Leitura |
|---|---|---|
| M01 · Limites dos domínios | 181 pares com anotação válida nos dois membros | 38,1% contra 37,0% nos extremos, q = 0,969. Sem enriquecimento convincente. |
| M02 · [Sequência e tradução](rna/README.md) | 385 pares com janelas completas | Diferença de +0,00087 na assimetria de uso de códons, q = 0,978. Sem medida direta de pausa. |
| M03 · [Química e estrutura](proteinas/README.md) | Trocas em 46 genes e 6.612 substituições medidas em RHO | A química separa os grupos. O ganho de previsão com a estrutura 3D foi inconclusivo em outro ensaio. |
| M04 · [Limiar metabólico](redes/README.md) | Treino em PDE6B e teste em RP2 e PRPF31 | Erro absoluto médio 0,609 contra 0,564 da média simples. A regra não se transferiu. |
| M05 · [Vizinhança na rede](redes/README.md) | Rede física e dados agregados de 14 grupos genéticos | Nenhuma das 24 associações passou pelo ajuste. A aparente relação dependeu do corte das ligações. |

## 4. Como repetir e interpretar os testes

- Selecionamos SNVs missense de exomas gnomAD v4 em GRCh38, filtros aprovados, contagem positiva, ao menos 100 mil alelos avaliados e frequência abaixo de 0,01%. Excluímos P/LP e submissões P/LP contribuintes de RP do catálogo. Sorteio sem reposição dentro de cada painel e gene, mesma substituição orientada no transcrito e mesma presença de CpG em torno da base alterada. Sementes por gene e painel. Os painéis com contexto exato exigem bases no mesmo éxon.
- As distâncias usam [AAindex](https://www.genome.jp/aaindex/) GRAR740104 e a escala de Kyte e Doolittle. K/R têm carga +1, D/E −1 e as demais 0. Uma troca envolvendo cisteína conta em qualquer direção. Para M01, exigimos identidade da sequência MANE com a do UniProt, disponível em 80 genes. Usamos o primeiro e último quinto do domínio, repetição ou hélice transmembrana de menor extensão que cobre a posição.
- Cada contraste com pelo menos 20 pares usa 100 mil permutações bilaterais trocando rótulos dentro dos pares. A média dá peso igual aos pares. Para cinco ou mais genes, os intervalos percentis usam 10 mil reamostragens de genes inteiros. Posições repetidas e critérios compartilhados limitam a independência. Os intervalos não incluem a incerteza de classificação.
- A estatística de espaçamento é a média de ln(1 + distância) após ordenar posições e manter empates. As janelas abrangem 5%, 10% ou 20% do comprimento, com passo de meia janela. Para cada período inteiro T, a potência é |Σ exp(2πi × posição / T)|² dividido pelo número de alelos. Recalculamos em cada permutação o máximo absoluto da diferença entre grupos em toda a busca de janelas ou períodos.
- O p empírico incorpora uma contagem extra no numerador e no denominador. Benjamini–Hochberg controla a taxa de falsas descobertas sob as hipóteses do método. A família principal reúne 27 contrastes e 24 testes espaciais. Os painéis alternativos, nulos simples, testes estruturais, metabólicos e de rede têm ajustes separados. O limiar de triagem é q abaixo de 0,05. Os resultados se sobrepõem e não são réplicas independentes.

Com Python 3.12 e as [dependências](../scripts/requirements.txt), o primeiro comando recalcula o núcleo estatístico sem rede a partir dos pares publicados. Os demais exigem o [cache do atlas](../atlas-mutacional/README.md) ou as [fontes da rodopsina](proteinas/README.md). Rode na raiz. Os subdiretórios de proteínas e redes têm comandos próprios.

```sh
python3 padroes-matematicos/dna/testar.py
python3 padroes-matematicos/dna/reparear.py
python3 padroes-matematicos/dna/controles.py
python3 padroes-matematicos/dna/espectro.py
```

[Classes em todos os genes](dna/classes.csv) · [Substituições e entropia de Shannon em bits](dna/substituicoes.csv) · [Contextos no sentido do transcrito](dna/contextos.csv). As 12 trocas na tabela de substituições seguem o sentido genômico. As entropias variam com o tamanho da amostra e não são testes de aleatoriedade.
