# Energia · a quantidade no tecido prediz o estado dos cones?

**A nova matriz permite medir glicose, lactato, NAD+, NADH, ATP e ADP na mesma amostra de retina. A pergunta sobre a função de cones individuais continua aberta.** A evidência contra usar o ATP do tecido como substituto do estado dos cones veio de outro experimento. Em uma condição de explante murino, o ATP atingiu 114% do controle e a densidade do marcador Arr3 ficou em 9%. Essa discordância é de médias experimentais, sem vínculo individual entre ensaios.

**Ressalva da revisão.** O ganho de ATP frente à persistência para prever Arr3 passou de −0,038 para +0,050 quando se omitiu FCCP. A omissão de cada braço variou entre −0,118 e +0,050. Esse diagnóstico posterior mostra a fragilidade da classificação média dos preditores. A discordância observada sob 1,9-DDF permanece. [Parecer e contra-análise](PARECER.md)

[Protocolo e adendos](PROTOCOLOS/ENERGIA.md) · [Primeira edição](../METABOLISMO.md) · [Fontes](../../../manifests/fase5_ext/energia_fontes.csv) · [Código](../../../scripts/fase5_ext/energia.py) · [Grupos e dispersão](../../../resultados/fase5_ext/energia/grupos.csv) · [Razões](../../../resultados/fase5_ext/energia/razoes.csv) · [Previsões e erros](../../../resultados/fase5_ext/energia/previsoes.csv)

![Razões metabólicas em P4 e separação entre razão de ATP e de Arr3 em explantes](../../../resultados/fase5_ext/energia/transferencia.png)

## O que foi testado fora do estudo de Feng

Cada razão r compara a média de um grupo com a média do seu próprio controle para o mesmo analito. Em cada ensaio usamos a razão observada de NAD+ para prever a razão de ATP, sem enviar o ATP do grupo de teste ao preditor. A previsão de referência mantém o nível do controle, razão 1. A previsão proporcional é rNAD+. A reta de comparação é 1 + 0,3980 × (rNAD+ − 1). Ajustamos apenas a inclinação a partir do [contraste RCS de Feng](../../../resultados/fase5/metabolismo/feng_razoes.csv), antes usado como teste. Para rNAD+ abaixo de 1 essa reta extrapola. Ratos RCS, camundongos com deleção de Nmnat1 e explantes WT foram analisados separadamente. O teste é de transferência de uma regra condicional entre sistemas, sem interpretação de efeito causal ou equivalência entre métodos.

### P4 · a escala muda a conclusão pontual

[Sokolov et al., 2021](https://pubmed.ncbi.nlm.nih.gov/34878972/) investigaram a deleção condicional de Nmnat1 na retina durante o desenvolvimento. A referência WT é o controle de ninhada Nmnat1 flox/flox sem Six3-Cre, em fundo 129/SV-E. Os dados 2 da figura 5 contêm intensidades de picos de LC-MS/MS de retina total. Conferimos as chaves dos analitos em cada idade porque as linhas mudam. Em P4, seis colunas de controle e seis KO. O artigo define n por animal. Faltam os identificadores de ninhada e não houve mascaramento. Em cada um dos 10.000 sorteios por braço, todos os analitos de uma coluna permaneceram juntos. Os intervalos percentis de 95% são condicionais à independência entre colunas e à calibração fixa em Feng.

| Escala em P4 | rNAD+ | rATP | Erro da persistência | Erro proporcional | Ganho do proporcional | Erro da reta RCS |
|---|---:|---:|---:|---:|---:|---:|
| Picos, alvo primário | 0,545 | 0,707 | 0,293 | 0,162 | +0,132 [−0,301 a +0,450] | 0,112 |
| Tabela relativa ao WT, auditoria posterior | 0,638 | 0,841 | 0,159 | 0,203 | −0,044 | 0,015 |

O **teste primário é inconclusivo**. O intervalo do ganho inclui zero. A reta atenuada apresentou ganho de +0,181 [−0,114 a +0,233]. A auditoria utilizou médias de seis valores relativos ao WT da primeira planilha da figura 5, painéis C e E. Ela alterou o sinal do ganho proporcional. Essa planilha usa o mesmo experimento e fornece os KO mas não os seis denominadores WT nem os fatores necessários para reproduzir a transformação dos picos. Não atribuímos as diferenças a um erro dos autores e não ajustamos a escala para obter concordância. Para ATP, a tabela relativa informa p ajustado de 0,50014.

Em P4, a razão entre as variações de ATP e ADP foi 0,853 [0,677 a 1,059]. A de NAD+ e NADH foi 0,788 [0,682 a 0,916]. São razões de razões de médias de sinais. Não se estimou a concentração molar nem o balanço redox de cada compartimento. Diferenciação interrompida, composição celular, massa de retina e escala analítica são explicações concorrentes para as mudanças.

Em **E18,5**, quatro colunas KO e três WT, rNAD+ foi 0,728 e rATP 3,314 [1,836 a 4,988]. A proporcionalidade errou 2,586 contra 2,314 da persistência. Os próprios autores não detectaram alteração metabólica significativa nessa idade. O número de colunas é pequeno, a comparação é exploratória, o bootstrap ignora parentesco e a escala é a de picos antes da transformação do artigo. Não se pode deduzir excesso fisiológico de ATP ou reconstruir uma trajetória individual até P4. Não há linha de glicose nessa parte da planilha.

### P4 · hipóteses sobre a oferta de energia

Em P4 a razão de glicose foi **1,330** [1,083 a 1,613] e a de lactato **0,594** [0,481 a 0,850]. Usar glicose tecidual como previsão proporcional de ATP elevou o erro para 0,623. Ganho de −0,330 [−0,606 a −0,073] frente à persistência, secundário e sem ajuste por multiplicidade. Glicose elevada pode indicar acúmulo por dificuldade de uso ou menor demanda. Lactato pode ser produto ou substrato. O dado não mede captação, oxidação ou transferência entre células.

| Previsão de rATP, medido 0,707 | Previsto | Erro absoluto |
|---|---:|---:|
| Persistência e M0 | 1,000 | 0,293 |
| Glicose | 1,330 | 0,623 |
| Lactato ou mínimo dos substratos | 0,594 | 0,112 |
| Média de glicose e lactato | 0,962 | 0,256 |
| Média multiplicada por rNAD+ | 0,524 | 0,182 |
| M1 · substratos | 1,003 | 0,297 |
| M2 · redox | 0,854 | 0,147 |
| M3 · combinação | 0,936 | 0,229 |
| M4 · capacidade dobrada nos dois braços | 0,967 | 0,261 |

Como rL é menor que rG nesta condição, a previsão pelo mínimo coincide exatamente com a de lactato. **As duas regras não são distinguíveis neste braço.** O ganho de +0,181 [−0,330 a +0,468] não identifica dependência conjunta. A comparação decisiva exige variação independente de glicose e lactato e uma condição em que a ordem se inverta.

Nos cinco simuladores, as medidas ao término da preparação foram usadas hipoteticamente como fatores iniciais. As razões de NAD+ e NADH modificaram separadamente os reservatórios normalizados correspondentes. A mediana de 256 razões pareadas de A final é uma previsão de cenário. A faixa central das premissas de M2, 0,701–0,970, não é incerteza biológica. O bolus fechado e o tempo arbitrário dos [modelos históricos](../../fase4/METABOLISMO.md) continuam sem calibração fisiológica. O erro pequeno de M2 em um grupo não demonstra que a disponibilidade de NAD controla o ATP.

## Explantes WT · dois níveis de discordância

[Chen et al., 2024](https://pubmed.ncbi.nlm.nih.gov/38739438/) mediram por RMN de prótons o tecido dos explantes de camundongo C3H WT cultivados de P9 a P15. Trata-se de uma fonte distinta do trabalho de Chen sobre sinalização de RHO. A tabela da figura 2 fornece médias e desvios-padrão na escala µM, n=5 explantes de animais distintos por condição. O artigo descreve normalização por quociente probabilístico. Não obtivemos a covariância entre analitos. A retirada do epitélio pigmentar da retina (EPR) modifica a composição e a preparação. As exposições 1,9-DDF e shikonin ocorreram de P11 a P15, FCCP de P13 a P15.

| Condição em relação ao controle comum | rNAD+ | rATP | rLactato | rArr3, células por 100 µm | ΔTUNEL na camada nuclear externa, pontos percentuais |
|---|---:|---:|---:|---:|---:|
| Sem EPR | 0,963 | 0,915 | 3,704 | 0,403 | +2,89 |
| 1,9-DDF | 1,341 | 1,137 | 0,614 | 0,089 | +6,31 |
| Shikonin | 1,107 | 0,558 | 0,729 | 0,678 | +17,29 |
| FCCP | 0,798 | 0,699 | 4,571 | 1,119 | +22,03 |

**NAD+ e ATP.** Nas quatro condições com pesos iguais, o [erro absoluto médio](../../../resultados/fase5_ext/energia/rmn_mae.csv) foi 0,241 para persistência, 0,225 para proporcionalidade e 0,194 para a reta de Feng. Sob shikonin o sinal médio de NAD+ aumentou enquanto o de ATP caiu. A regra proporcional errou 0,549 nesse braço. A aparente vantagem média da reta depende de condições que usam o mesmo controle. Os quatro erros não são réplicas independentes. O teste não demonstra uma relação universal.

**ATP e marcador de cones.** A extensão pós-inspeção comparou o ATP tecidual com a densidade de células positivas para arrestina de cone (Arr3) da figura 1. Prever rArr3 por rATP deu [MAE 0,525 contra 0,487 da razão constante 1](../../../resultados/fase5_ext/energia/arr3_mae.csv). O braço 1,9-DDF reuniu o maior ATP médio e a menor marcação. Sob FCCP a marcação média ficou acima do controle, com p=0,22 segundo os autores, apesar do TUNEL elevado na camada externa. Os [denominadores](../../../resultados/fase5_ext/energia/marcadores.csv) provêm do texto, com n=9 para controle de histologia e n=5 por braço. A legenda generaliza n=5. As três imagens por explante no TUNEL não são animais independentes.

Esse desacordo limita o uso do ATP tecidual como substituto de um marcador de cones. Medições de RMN e histologia foram confrontadas por condição, sem associação individual. Mudança de expressão de Arr3 pode mudar a contagem. TUNEL não identifica por si só o tipo de célula. A [avaliação pública do artigo](https://pmc.ncbi.nlm.nih.gov/articles/PMC11090511/) discute a contribuição do EPR e de outros tipos celulares, a maturação incompleta, a especificidade dos compostos e a ausência de rastreamento isotópico. Esses dados não permitem atribuir um fluxo específico a cones, quantificar sobrevivência longitudinal ou demonstrar recuperação elétrica.

## Decisão e reprodução

A lacuna de medidas metabólicas conjuntas foi **parcialmente resolvida em retina total**. Para decidir H01, priorizar medidas com identidade de cone e unidade biológica que liguem captação e uso dos substratos, ATP/ADP e NAD+/NADH calibrados e resposta luminosa em um estágio definido. Reservar um sistema independente e distinguir perda de células, de marcadores e de função. A coleta pública do Dryad de Wögenstein permanece limitada. As consultas HEAD dos pacotes de lactato P23H e redox WT (arquivos 4960336 e 4960343) retornaram HTTP 403, assim como o registro de software Zenodo 22768263. Não há evidência de que os dados tenham sido retirados. [Inventário da edição anterior](../../../manifests/fase5/metab_dryad.csv).

A busca dirigida por PubMed combinou retina ou fotorreceptores, metabolismo ou glicose/lactato, degeneração e periódicos com suplementos numéricos acessíveis. Conferimos os dois artigos, identificadores, métodos e suplementos no PMC. Não foi uma revisão sistemática. Protocolos locais em `4116579` (primário), `5f23b24` e `4adb69c` (auditorias após inspeção). As quatro entradas externas do cálculo totalizam 377.383 bytes, em CC BY 4.0. O [manifesto](../../../manifests/fase5_ext/energia_fontes.csv) inclui duas consultas documentais adicionais e a tabela de calibração local. O executor verifica SHA-256 e usa o ambiente da primeira edição da Fase 5.

```sh
python3 scripts/fase5_ext/energia.py --obter
python3 scripts/fase5_ext/energia.py
python3 scripts/fase5_ext/energia_conferir.py
python3 -m unittest discover -s tests/fase5_ext -p 'test_energia*.py' -v
```

A opção de obtenção baixa somente entradas ausentes para `../scratch/energia` ou `ENERGIA_CACHE`. Sem ela o cálculo é offline. Os oito testes de integridade, amostragem e cálculo funcionam com o clone e as dependências instaladas. Uma segunda execução em cache novo produziu seis CSV e um PNG com hashes idênticos. Uma [segunda implementação](../../../scripts/fase5_ext/energia_conferir.py) deste eixo leu os picos pela posição de cada linha nas planilhas. Conferiu as razões por analito nas duas escalas, os percentis por animal das razões simples, os limites do ganho proporcional e os cinco erros médios dos explantes com tolerância absoluta de 5,1 × 10⁻⁹. A checagem não recalcula M0–M4 e não constitui revisão humana independente. Nenhuma medição individual humana foi usada.
