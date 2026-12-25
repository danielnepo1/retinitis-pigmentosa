# Energia dos bastonetes em minutos

**F2 · reanálise de médias publicadas.** Quanto da curva de um sensor em retinas de camundongos Rho P23H/+ se consegue prever com um ajuste em WT e o basal do grupo P23H/+? O erro depende da condição. Com lactato, até a média WT sem ajuste teve menor erro que o modelo. As curvas disponíveis ainda não permitem prever um animal reservado.

## O que foi medido

[Wögenstein et al., Science Advances, 2026](https://doi.org/10.1126/sciadv.aeg8687) mediram o tempo de vida de fluorescência do sensor ATeam1.03 em cortes de retina. A ligação de ATP reduz o tempo de vida. O aumento do sinal em nanossegundos (ns) acompanha depleção de ATP. Converter ns em concentração requer calibração independente na mesma preparação. As escalas físicas deste módulo são minutos de aquisição e ns de leitura. O [motor metabólico da v1](../lab/energia.md) continua em tempo arbitrário.

| Painel | Sistema e condição | Cortes | Animais informados |
|---|---|---:|---:|
| 2D(a) | WT 129S6, 8–12 semanas, sem lactato | 6 | 6 |
| 2D(b) | WT 129S6, 8–12 semanas, com lactato | 8 | 5 |
| 5B | P23H/+ C57B6/J, 8 semanas, sem lactato | 7 | 5 |
| 5D | P23H/+ C57B6/J, 8 semanas, com lactato | 6 | 5 |
| S2A | WT 129S6, controle | 3 | 3 |
| S2C | WT 129S6, recuperação | 5 | 2 |

Números por painel. As identidades compartilhadas entre painéis são desconhecidas. Não somar os denominadores. Os fundos genéticos e as idades diferem. O contraste não isola um efeito da variante. As médias já eram públicas e orientaram esta análise exploratória. Não houve teste cego, validação externa ou mensuração de função visual.

[Dryad 463784](https://doi.org/10.5061/dryad.gxd25482w) registra 5.633.954.818 bytes nos três pacotes priorizados, conforme o [inventário](../../manifests/fase5/metab_dryad.csv). Foi possível verificar os [metadados DataCite](https://api.datacite.org/dois/10.5061/dryad.gxd25482w). Os acessos ao depósito e à API, inclusive ao README, retornaram HTTP 403 neste ambiente. Isso limita esta execução. O conteúdo dos pacotes, as configurações e os vínculos por animal, sessão, corte e lote seguem sem confirmação. Nenhum pacote bruto foi incorporado.

## Digitalização e fronteira temporal

Os [traços principais](../../manifests/matrix/energy_traces.json) e [suplementares](../../manifests/matrix/energy_supplement.json) são adaptações de gráficos de Wögenstein et al. sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cada tabela inclui o DOI, a referência ao painel, o endereço do PDF, a transformação aplicada e hashes. O [extrator](../../retina_matrix/energy_digitize.py) rejeita outra edição.

* Para as Figuras 2 e 5, o extrator recupera os JPEG originais com Poppler. A origem dos pixels fica no canto superior esquerdo. As marcas de 0 e 35 minutos e de 1,4 e 2,4 ns definem as escalas afins. A média é identificada pela cor em cinco colunas vizinhas. Quando o traço fica encoberto, usa-se o centro da banda simétrica de desvio padrão. Isso ocorreu em 6 dos 216 pontos gráficos. O desvio máximo entre leituras foi de 3,04 pixels.
* A grade de amostragem do desenho é de 25 segundos. Cada curva tem 6 pontos basais de 1,25 a 3,33 min, antes da troca de meio em 3,5 min, e 48 pontos de 3,75 a 23,33 min. O trecho após a segunda troca fica de fora. Esses pontos amostram uma linha impressa. Não constituem réplicas independentes.
* Na Figura S2, os 159 vértices de duas médias provêm dos traços vetoriais do PDF. As escalas usam 0 e 30 min, 1,4 e 2,4 ns. Descarta-se o início até o quarto vértice para compatibilidade com os demais painéis.
* As inclinações tabuladas em `slopes` vêm dos pontos médios em 2D(c), 2E(c) e 5E, [medidos separadamente](../../manifests/fase5/metab_leituras.csv). A faixa varia cada média e a origem compartilhada em ±2 pixels. As inclinações publicadas usam janelas próprias. Não se deve substituí-las pelas inclinações de toda a trajetória.

## Modelo e teste de transferência

O [balanço](../../retina_matrix/energy_model.py) é deliberadamente reduzido. Uma reserva normalizada disponível A e sua contraparte D = 1 − A satisfazem dA/dt = sD − dA. As taxas positivas de reposição s e consumo d estão em min⁻¹. Em cada fase constante, a solução analítica converge para s/(s+d), com taxa s+d. A função `step` retorna as trocas integradas e verifica a conservação. Para taxas nulas o estado permanece fixo. Testes com subdivisão do tempo verificam a convergência.

O leitor soma basal, deriva linear e ganho vezes D/(1 + saturação × D). Sob partida em A = 1 e resposta linear, o incremento tem forma exponencial. Os gráficos sustentam o ajuste da forma reduzida

    Δτ(t) = amplitude × [1 − exp(−taxa × max(t − atraso, 0))]

com t em minutos desde a troca. Amplitude, taxa conjunta e atraso total são efetivos. Mesmo na hipótese linear, a amplitude combina ganho e d/(s+d). Não se separam aporte, demanda, calibração, difusão e atraso do leitor. A deriva e a saturação ficam fixadas em zero nesta aplicação gráfica. O ajuste por mínimos quadrados usa pesos iguais porque inexiste incerteza instrumental por leitura. Uma banda de desvio padrão entre cortes não substitui esse controle.

Há nove inicializações, taxa de 0,01/duração a 10/passo mínimo, atraso de zero a metade da janela e amplitude não negativa. Registram-se posto jacobiano, limites ativos e soluções distintas a até 1% do menor custo. Esse diagnóstico local não prova identificabilidade global. Para cada condição, o ajuste usa **só a média WT** subtraída de seu basal. A previsão em P23H/+ acrescenta exclusivamente a média prévia de P23H/+. Não há reajuste com dados posteriores. O erro absoluto médio (MAE) integra o módulo do erro pela regra trapezoidal e divide pelo intervalo observado.

| Condição em P23H/+ | Modelo, ns | Persistência, ns | Média WT, ns | WT alinhado ao basal, ns |
|---|---:|---:|---:|---:|
| Sem lactato | 0,01338 | 0,17221 | 0,08310 | 0,01362 |
| Com lactato | 0,08634 | 0,17144 | 0,06523 | 0,08626 |

A diferença entre modelo e média alinhada é menor que 0,00025 ns nos dois casos. Ao ler todas as curvas pelo centro da banda e refazer o ajuste, a diferença com lactato troca de sinal. As leituras alternativas podem mudar uma ordenada em até 0,00764 ns. **Não há vantagem robusta sobre a média alinhada.** O [relatório](../../manifests/matrix/energy.json) contém curvas, parâmetros, erros de inclinação, viés, raiz do erro quadrático médio e análise de sensibilidade.

**Estabilidade e recuperação.** O controle S2A até 23,5 min apresentou inclinação de +0,000246 ns/min e desvio quadrático médio residual de 0,00380 ns após remover a tendência linear. Trata-se da média de tecido e instrumento juntos. Em S2C, aplicar o modelo 2D(a) ao basal daquele painel deu MAE de 0,06015 ns antes do retorno em 21,5 min, contra 0,09176 ns pela persistência. O primeiro cruzamento descendente da metade do incremento, por interpolação entre vértices, ocorreu cerca de **2,79 min após o retorno**. A referência superior é a média dos três últimos pontos antes do retorno. Os três últimos pontos da curva ficaram 0,01555 ns acima do basal. Essa recuperação é uma descrição observada do sinal médio. O modelo não prevê a fase de retorno.

## Reprodução

Da raiz, com as dependências da Matrix instaladas, o cálculo normal dispensa rede, PDFs e bibliotecas de extração.

```sh
python -m retina_matrix.energy | cmp - manifests/matrix/energy.json
python -m unittest discover -s tests/matrix -p 'test_energy*.py'
```

Para auditar desde os [originais](https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/PMC13644791.1.pdf) e o [suplemento](https://pmc-oa-opendata.s3.amazonaws.com/PMC13644791.1/sciadv.aeg8687_sm.pdf), usar também `pdfimages`, Pillow e PyMuPDF (extração verificada com 1.26.6).

```sh
python -m retina_matrix.energy_digitize PMC13644791.1.pdf | cmp - manifests/matrix/energy_traces.json
python -m retina_matrix.energy_digitize --supplement sciadv.aeg8687_sm.pdf | cmp - manifests/matrix/energy_supplement.json
```

## Futuras séries com identificação por animal

O comando `python -m retina_matrix energy-series arquivo.csv` processa localmente uma tabela autorizada. A primeira linha UTF-8 deve ser exatamente

```csv
kind,study,protocol,control_sha256,sensor,region,genotype,strain,age_weeks,condition,group,batch,animal,session,slice,minute,lifetime_ns,noise_ns,drift_ns_min
```

* Uma aquisição por linha. `kind` aceita `synthetic` ou `retrospective`. Um único estudo, protocolo, sensor `ATeam1.03`, região `mouse_rods` e referência de controle por tabela. `control_sha256` declara o hash em hexadecimal minúsculo dos controles usados pelo custodiante. A checagem de formato não valida o conteúdo nem o consentimento.
* Manter identificadores internos consistentes de animal e lote em toda a tabela. Cada animal e lote pertence a uma partição. Sessões são aninhadas no animal e cortes na sessão. `strain` é o fundo genético, único por genótipo. Informar idade em semanas. `condition` separa `depletion` e `lactate`.
* Atribuir previamente WT a `train` (≥2 animais), `interval` (opcional) e `test`. Manter P23H/+ em `transfer`. Por condição, cada série precisa da mesma grade relativa à troca, com ≥3 tempos negativos desde −3,5 min e ≥6 tempos não negativos uniformes até 20 min. Excluir a recuperação.
* Fornecer tempo de vida e incerteza de leitura positiva em ns e deriva independente em ns/min. Usar controles anteriores ao teste. A rotina remove a deriva para estimar o basal e a reinsere na previsão. Não infere metadados pelo nome do arquivo.
* A [rotina](../../retina_matrix/energy_series.py) pondera animais igualmente, depois sessões e cortes dentro do animal. O ajuste incorpora a escala de ruído dos controles e correlação AR(1) estimada apenas no treino. Mostra dispersão de trajetórias entre animais e entre sessões repetidas. A falta de réplica deixa a estimativa de sessão ausente. Falta de direção compatível, posto deficiente ou limite ativo bloqueiam o ajuste.
* No teste, o MAE integrado dá o mesmo peso final a cada animal. O ganho é MAE da referência menos MAE do modelo. Com pelo menos dois animais, 2.000 reamostragens pareadas por animal, semente 314159, fornecem faixas percentis de 95% condicionais ao ajuste. Poucos animais e dependência intralote limitam fortemente a precisão.
* O envelope das soluções semelhantes se expande pelo quantil conforme dos máximos desvios de cada animal da partição `interval`. Com n ≥ 9, usa-se a estatística de ordem teto de 0,9 × (n+1). A cobertura simultânea observada em WT exige cobrir a trajetória inteira de todos os cortes do animal. A interpretação nominal requer intercambialidade. A faixa não é transferida a P23H/+.

O CSV nunca é publicado pelo módulo. O resultado inclui hash do arquivo e estatísticas agregadas. As séries sintéticas ficam isoladas nos testes, em F1. A análise retrospectiva exige auditoria de controles, independência dos lotes, margem e tolerância de erro justificadas, reservas externas e revisão antes de uso preditivo. Nenhum arquivo autoriza promoção automática.
