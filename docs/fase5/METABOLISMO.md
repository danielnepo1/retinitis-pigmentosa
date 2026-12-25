# Energia disponível e energia utilizável na retina

**A regra que transferiu a média de duas classes celulares WT para bastonetes P23H errou mais do que prever ausência de resposta ao lactato.** Usar apenas bastonetes WT reduziu o erro nessa condição retida. Num segundo estudo, a previsão de que o ATP aumentaria na mesma proporção que o NAD+ também errou mais do que a persistência. Os resultados provêm de um contraste agregado por domínio. A diversidade de classes celulares e a disparidade entre medidas impedem uma calibração conjunta de H01 em cones.

[Protocolo inicial](PROTOCOLOS/METABOLISMO.md) · [Fontes e licenças](../../manifests/fase5/metab_fontes.csv) · [Tabelas](../../resultados/fase5/metabolismo/)

![Dois testes de transferência metabólica com incertezas de leitura e de simulação](../../resultados/fase5/metabolismo/testes.png)

## Em quais células o lactato compensou a retirada de glicose?

Wögenstein et al. mediram o tempo de vida de fluorescência do sensor de ATP ATeam1.03 em cortes oculares agudos de camundongo. A queda de ATP aumenta esse tempo. A taxa de depleção é a inclinação de τMC por minuto. Na aglicemia com bloqueio de transporte de glicose, o protocolo compara ausência ou presença de lactato. O grupo com lactato já o recebia antes da aglicemia. O intervalo de aglicemia era de 20 min nos bastonetes e 40 min nos neurônios internos. A luz de leitura ativa os bastonetes. Os autores analisaram uma região sem segmentos externos para bastonetes e o quadro inteiro para neurônios internos. Mudanças na demanda, no acesso ao meio e no metabolismo das células adjacentes também podem explicar diferenças. [Artigo e métodos](https://pubmed.ncbi.nlm.nih.gov/42842674/)

| Grupo e idade | Cortes / animais sem lactato | Cortes / animais com lactato | Inclinações sem → com lactato, ns/min | Redução da inclinação e sensibilidade a ±2 px |
|---|---:|---:|---:|---:|
| Bastonetes WT 129S6, 8–12 semanas | 6 / 6 | 8 / 5 | 0,04434 → 0,02232 | 49,7% [47,8 a 51,5] |
| Neurônios internos WT 129S6, 8–12 semanas | 8 / 6 | 9 / 5 | 0,00644 → 0,00006 | 99,0% [95,1 a 103,1] |
| Bastonetes Rho P23H/+ em C57B6/J, 8 semanas | 7 / 5 | 6 / 5 | 0,04353 → 0,02940 | 32,5% [30,9 a 34,1] |

A estimativa é 1 − inclinação média com lactato / inclinação média sem lactato. O limite acima de 100% corresponde a uma possível inclinação levemente negativa perto de zero. Os intervalos consideram só a precisão da leitura gráfica. Os dados de corte e animal correspondem a N e n nas legendas. Pode haver várias fatias por animal ou animais em mais de uma condição. Não somamos os denominadores. A porcentagem se refere à inclinação, sem conversão em quantidade de ATP ou função visual.

| Previsão para P23H/+ | Redução prevista | Erro absoluto, pontos percentuais | Faixa do erro de leitura |
|---|---:|---:|---:|
| Efeito nulo do lactato sem glicose | 0% | 32,5 | 30,9–34,1 |
| Substituição completa | 100% | 67,5 | 65,9–69,1 |
| Média das classes WT | 74,3% | 41,9 | 37,4–46,4 |
| Mesma classe, bastonetes WT | 49,7% | 17,2 | 13,8–20,6 |

A classe reduziu o erro da transferência em 24,7 pontos percentuais em relação à média WT. Mesmo a regra por classe superestimou a resposta dos bastonetes P23H/+. Os fundos genéticos, faixas etárias e alterações da camada nuclear externa diferem. Não se pode atribuir o resíduo à mutação. A regra de efeito nulo testa a forma extrema de dependência conjunta. A coexistência de glicólise e fosforilação oxidativa como requisitos para manter o ATP basal continua compatível com compensação parcial por outra fonte.

No teste de direção, sem glicose inicial e mudando o lactato normalizado de 0 para 1, M1, M3 e M4 elevaram A final em todos os 256 sorteios. M0 e M2 foram invariantes por construção. A mediana da mudança foi +0,342 em M1, +0,291 em M3 e +0,417 em M4. Mantivemos em M4 a capacidade duplicada em ambos os cenários. São resultados de um bolus teórico. A ausência de uma relação calibrada entre A final e inclinação de τMC impede escolher entre esses três modelos por esse teste. [Simulações](../../resultados/fase5/metabolismo/lactato_simulado.csv)

### O que havia no Dryad

O [inventário](../../manifests/fase5/metab_dryad.csv) da versão 10, ID 463784, soma 13.427.285.438 bytes. A cópia renderizada do README foi lida no [registro público CC0](https://doi.org/10.5061/dryad.gxd25482w). O download direto do arquivo README retornou HTTP 403. Os 13 pacotes listados contêm imagens, regiões e configurações de análise segundo o README. A lista não expôs planilhas pequenas de resultados. Figuras 2 e 5, 4,65 GB combinados, seriam a entrada para uma reanálise do ATP de WT e P23H. Figura 3 trata o bloqueio oxidativo, 4 e 6 o lactato, S6 o redox basal e S3 e S8 as respostas de cálcio. Os dois ZIPs de código mencionados no README não aparecem entre os 14 itens. O registro aponta para [software no Zenodo](https://doi.org/10.5281/zenodo.22768263), com metadados consultados via DataCite e lista de arquivos inacessível nesta execução.

A análise usou a versão CC BY 4.0 do [artigo de Wögenstein et al.](https://doi.org/10.1126/sciadv.aeg8687) e as médias dos painéis 2D(c), 2E(c), 5E. Não baixamos os ZIPs de imagens. Em páginas 4 e 8 do PDF, extraímos os JPEG originais com pdfimages, identificamos manualmente linha média, marcas zero e superior e conferimos por código a marca horizontal colorida. [Coordenadas](../../manifests/fase5/metab_leituras.csv) em pixels desde o canto superior esquerdo. Para cada média, a inclinação é o valor da marca superior vezes (y_zero − y_média)/(y_zero − y_topo). O ganho fracionário cancela a escala. Para calcular extremos variamos em ±2 px as duas ordenadas e a origem comum por painel. A reanálise mais informativa exigiria a exportação das inclinações com ID de animal, corte, protocolo e janela de ajuste, incluindo controles de fundo genético compatível.

## Até onde NAD+ prediz ATP na retina RCS?

[Feng et al.](https://pubmed.ncbi.nlm.nih.gov/42365006/) publicaram o arquivo de dados da Figura 4. O contraste é entre retinas de ratos RCS, modelo associado a MERTK, com e sem a exposição experimental do artigo. A referência RDY usa água. A exposição iniciou em P21 segundo os métodos. O texto de resultados associa os ensaios de energia ao período de quatro semanas e informa coleta em P51. Também usa o termo intragástrico, enquanto os métodos descrevem água de beber. Mantivemos o rótulo do grupo. As tabelas de metabolismo não permitem resolver essa divergência. O grupo RDY com NMN foi conservado na auditoria e não entra na calibração.

| Painel e variável | Entradas por braço | RDY água | RCS água | RCS NMN | Razão entre as médias RCS e faixa condicional |
|---|---:|---:|---:|---:|---:|
| 4a NAD+, ng/ml no eixo | 8 pools de dois ratos | 7,814 | 2,101 | 4,676 | 2,225 [1,955 a 2,566] |
| 4c ATP, nmol/mg proteína | 10 | 1,298 | 0,782 | 1,163 | 1,488 [1,370 a 1,622] |
| 4d OCR, pmol/min/μg proteína | 10 | 125,55 | 75,87 | 113,03 | 1,490 [1,445 a 1,539] |
| 4r amplitude b fotópica a 10 cd·s/m² | 12 | 132,50 | 18,62 | 55,00 | 2,954 [2,176 a 3,958] |

Planilha “The relevant raw data.xlsx”, folha “Figure 4”. Linhas 4–7, 18–21 e 25–28. Em 4r, linha 122 e grupo NMN de quatro semanas. O rótulo em 4a é NAD na planilha e NAD+ na figura e no método. Os métodos mencionam normalização por proteína, e o eixo mostra ng/ml. Usamos a razão na escala fornecida. Em 4d, a legenda descreve ratos, mas o método de OCR detalha HsRPE. A amplitude da onda b não tem unidade declarada na planilha. Os olhos foram registrados individualmente e não há vínculo explícito com animal na planilha. Para 4c, 4d e 4r, preservamos os valores n publicados sem assegurar que cada entrada corresponda a um animal distinto. Cada razão usa o denominador do seu próprio ensaio. A agregação por tecido também pode refletir diferenças em composição e número de células sobreviventes. [Grupos e desvios](../../resultados/fase5/metabolismo/feng_grupos.csv) · [Razões](../../resultados/fase5/metabolismo/feng_razoes.csv)

**Auditoria exploratória posterior à leitura.** Na mesma posição da planilha, três de dez números de ATP e seis de dez números de OCR coincidem exatamente entre os dois braços RDY. Em 4a, as oito diferenças RDY são números inteiros na escala publicada, verificados com tolerância de 10⁻⁹. A organização das colunas e as transformações precisam de esclarecimento. A observação não determina a causa nem permite parear animais. Os controles RCS e RDY não foram removidos. Os percentis de 2,5 e 97,5% decorrem de 10.000 reamostragens independentes das entradas em cada braço RCS, PCG64 52026. São diagnósticos condicionais a uma independência não verificada. A incerteza biológica, a preparação em pools e eventuais dependências entre ensaios não estão resolvidas. [Auditoria tabular](../../resultados/fase5/metabolismo/feng_auditoria.csv)

### Teste de previsão condicional

Isolamos o ATP do braço RCS + NMN da função de previsão. Usamos a razão média experimental de NAD+ de 2,225 como entrada. O contraste é interno ao artigo e os resultados qualitativos já eram conhecidos. Os parâmetros dos modelos vêm da Fase 4 sem reajuste. Em cada sorteio, multiplicamos o pool NAD total inicial por 2,225 mantendo a fração oxidada. Dividimos A final pela saída sem perturbação e resumimos as 256 razões. M4 também duplica a capacidade. Na sensibilidade de M3 alteramos somente N, preservando H. Medir NAD+ não permite identificar o total ou a fração oxidada.

| Regra ou modelo | Razão prevista | Erro absoluto contra 1,488 |
|---|---:|---:|
| Persistência, M0 e M1 | 1,000 | 0,488 |
| Referência RDY | 1,660 | 0,172 |
| Proporcionalidade direta ao NAD+ | 2,225 | 0,738 |
| Reta com intercepto calibrada em RDY e RCS sem exposição | 1,298 | 0,190 |
| M2 redox | 1,300 | 0,188 |
| M3 combinado | 1,029 | 0,459 |
| M4 capacidade e redox | 1,118 | 0,370 |
| Sensibilidade de M3 apenas com N oxidado | 1,023 | 0,465 |

M2 teve o menor erro entre os cinco modelos, ainda superior ao do comparador RDY. O intervalo central das premissas de M2 vai de 1,023 a 2,064. A amplitude de M3 ficou entre 1,000 e 1,444, com sobreposição à faixa de reamostragem experimental. Um grupo retido não distingue causalmente redox de capacidade. Diferentes reservas e mudanças de composição celular podem produzir o mesmo resultado. Em M4 persiste a equivalência algébrica entre capacidade e um reescalonamento de taxas. Os grupos com maior ATP também tiveram médias mais altas de OCR e de amplitude b, sem informação para estimar covariação individual ou mediação. [Comparação completa](../../resultados/fase5/metabolismo/atp_previsoes.csv)

## Extensão exploratória em cones rd1

O resultado qualitativo de [Xue et al.](https://pubmed.ncbi.nlm.nih.gov/33847261/) já era conhecido. A [extensão](PROTOCOLOS/METABOLISMO_XUE.md), registrada após as duas análises anteriores e antes da leitura das barras, mede em quais condições uma regra treinada no meio com lactato erra. Os autores mediram PercevalHR, repórter do estado ATP/ADP, em cones de retinas de camundongos rd1 (Pde6b) aos 20 dias pós-natais. O tecido passou por 12 minutos de incubação antes da microscopia. Os valores foram normalizados pelo controle do mesmo meio. As razões descrevem mudanças relativas ao controle em cada condição. Não se conhece a diferença absoluta de ATP/ADP entre os meios.

| Painel e meio | Imagens por braço | Razão aproximada entre as barras | Limites de leitura |
|---|---:|---:|---:|
| 4B, glicose alta | 45 | 0,633 | 0,576 a 0,691 |
| 4B, lactato | 27 | 1,230 | 1,163 a 1,305 |
| 4B, piruvato | 24 | 1,209 | 1,143 a 1,282 |
| 4C, lactato | 36 | 0,723 | 0,676 a 0,769 |
| 4C, piruvato | 36 | 0,971 | 0,925 a 1,018 |

Em 4B a razão Txnip/controle inverteu a direção entre glicose e os outros dois meios. Transferir 1,230 do lactato errou 0,597 em glicose e 0,022 em piruvato. O MAE de 0,309 excedeu o nulo de 0,288, mas as faixas de leitura se sobrepõem. Além disso, com apenas dois alvos em lados opostos de 1, qualquer previsão constante entre os dois dá o mesmo MAE mínimo. A inversão de sinal é mais informativa que a classificação por erro.

Em 4C, ambos os braços têm Txnip. A diferença entre as razões siLdhb/siNC de lactato e piruvato foi aproximadamente −0,249, entre −0,342 e −0,156 sob variação de leitura. Essa diferença é compatível com um passo de utilização de lactato dependente de LDHB. Não estabelece fluxo metabólico, benefício funcional ou recuperação visual. Os meios também diferem por concentração e formulação. O artigo menciona duas concentrações de piruvato nos métodos e uma barra agregada de comparação em cada painel. Os valores entre colchetes são imagens de regiões de interesse, aproximadamente três por retina. A ligação entre imagem, retina e animal não consta do gráfico. O número de réplicas biológicas independentes continua indeterminado para este teste.

A leitura usa o [JPEG 4 em CC BY 4.0](https://pmc.ncbi.nlm.nih.gov/articles/PMC8081528/), 695 × 710 pixels, e a mesma convenção de coordenadas da análise anterior. Devido à sobreposição de pontos, conferimos os topos no PDF de 10.314.263 bytes, p. 8, imagem 2086 × 2130. O topo do piruvato tratado de 4B fica em y ≈ 336 nessa imagem e y ≈ 111,5 no JPEG principal. Variamos cada ordenada e a origem em ±2 px no JPEG, propagando conservadoramente os limites marginais. As faixas ignoram a dispersão biológica. A versão PDF foi uma conferência manual adicional dentro do orçamento, dispensável para refazer os cálculos. [Coordenadas](../../manifests/fase5/metab_xue.csv) · [Razões](../../resultados/fase5/metabolismo/cones_grafico.csv) · [Erros](../../resultados/fase5/metabolismo/cones_transferencia.csv) · [Contraste LDHB](../../resultados/fase5/metabolismo/cones_ldhb.csv)

## O que continua em aberto

A reanálise quantitativa dos três artigos favorece discriminar resposta por tipo celular, estado e substrato ao formular o próximo teste. Trata-se de ensaios diferentes em retina de rato, bastonetes e neurônios internos de camundongo e cones rd1. Nenhuma linha individual foi unida entre eles. Para avaliar H01 diretamente, faltam dados por unidade biológica de cones viáveis com atividade energética, substratos, redox, função e seguimento comparáveis. O controle prioritário é reservar um genótipo ou experimento completo, com função medida independentemente da sobrevivência e das mudanças do sensor. Os dados de RNA não substituem essas medições.

O [registro do PRODYGY](https://clinicaltrials.gov/study/NCT05748873) continuava ativo, sem recrutamento e sem resultados postados na consulta de 24/12/2026. Registra 33 participantes e atualização de 15/05/2026. O desfecho primário de segurança e tolerabilidade e a modalidade SPVN06 não conferem validação clínica a esses contrastes.

## Reprodução

O [programa](../../scripts/fase5/metab.py) requer o ambiente fixado da Fase 4 e pdfimages, testado no Poppler 25.03.0. Na raiz do repositório, executar em ambiente virtual com [essas dependências](../../scripts/fase4/requirements.txt).

```sh
python3 scripts/fase5/metab.py --obter
python3 -m unittest discover -s tests/fase5 -p 'test_metab*.py' -v
```

A opção de obtenção busca apenas entradas ausentes no diretório externo `../scratch/fase5/metab` ou `METAB_CACHE`, com SHA-256 e tamanhos verificados. Os arquivos usados pelo cálculo são `woeg.pdf`, `feng.zip` e `xue4.jpg`, 13.024.778 bytes ao todo. Para executar offline com esses arquivos, omitir `--obter`. O material de Xue e PRODYGY reutilizado da Fase 4 para contexto está em `../scratch/metab`. As versões dos artigos e DOI estão no [manifesto](../../manifests/fase5/metab_fontes.csv). A conferência manual das escalas e a extração de metadados dos artigos estão documentadas e não são repetidas pelo executável. A função de previsão de ATP recebe exclusivamente as médias permitidas, sem ATP do grupo de teste. As demais regras usam grupos de ancoragem em argumentos separados. Sete testes conferem chaves, denominadores, escala, ausência de dados, controles nulos e independência computacional das previsões. A reutilização de dados dos próprios artigos impede chamar os contrastes de replicação biológica externa.
