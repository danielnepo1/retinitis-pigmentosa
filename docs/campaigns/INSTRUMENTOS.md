# Instrumentos de RHO

**A calibração da leitura de superfície permanece bloqueada.** As quatro tabelas de controles WT e vetor vazio medem sinalização em levedura. Usá-las para definir o ruído instrumental de superfície em células HEK293T misturaria sistemas e escalas. A [auditoria](../../retina_campaigns/instruments.py) devolve `calibrated=false`. Nenhum ajuste entra no simulador.

## Superfície em HEK293T

A [Fase 5](../fase5/RHO.md) avaliou o log₂ da razão de intensidade de superfície com 9-cis-retinal e na condição Apo. O ajuste histórico usa 653 trocas em 47 posições de McKee. O teste externo usa 102 trocas em 74 posições de Roushar, após excluir sobreposição e dados incompletos. Os dois estudos compartilham pesquisadores e plataforma.

O módulo verifica se os grupos de posições são disjuntos e recalcula o erro absoluto médio (MAE) das [previsões congeladas](../../resultados/fase5/rho/predicoes.csv). Primeiro calcula a média dos erros em cada posição, depois a média entre posições. A referência M0 obteve 0,55806. O modelo B com dois basais obteve 0,39983 e o modelo A com a resposta a YC-001 obteve 0,42132. O ganho B − A foi **−0,02148**. O critério de melhora falhou.

Os [intervalos históricos](../../resultados/fase5/rho/contrastes.csv) de 95% abrangem zero. Com 10.000 reamostragens por posição e previsões fixas, o intervalo nominal vai de −0,04586 a +0,00202. Com 2.000 reajustes, vai de −0,07067 a +0,00481. A auditoria lê esses intervalos da tabela original. A incerteza se refere ao ganho preditivo. Faltam controles instrumentais replicados de superfície identificados por lote para estimar o ruído de medição.

## Sinal em levedura

A [extração das tabelas S5.2 a S5.5](../../manifests/fase5_ext/rho_colonias.csv) da [tese de Scott](https://hdl.handle.net/1807/102948) contém 12 leituras de controle em unidades arbitrárias. A análise usa só o tipo selvagem de plasmídeo (WT) e o vetor vazio. Confere cada mediana contra a [normalização histórica](../../resultados/fase5_ext/rho/normalizacao.csv).

| Tabela reservada | n por controle | WT mediano | Vetor mediano | WT − vetor | WT previsto | Vetor previsto |
|---|---:|---:|---:|---:|---:|---:|
| S5.2 | 2 | 7,85 | 1,50 | 6,35 | 8,99 | 1,355 |
| S5.3 | 1 | 8,99 | 1,10 | 7,89 | 7,85 | 1,50 |
| S5.4 | 2 | 10,95 | 1,355 | 9,595 | 7,85 | 1,50 |
| S5.5 | 1 | 7,71 | 1,63 | 6,08 | 8,99 | 1,355 |

Em cada rodada, a mediana das medianas das outras três tabelas prevê cada controle da tabela reservada. Dando o mesmo peso às quatro tabelas, o MAE foi **1,665** para WT e **0,24125** para vetor. Essa comparação exploratória descreve a variação entre tabelas.

Em S5.2 o WT variou de 5,8 a 9,9 e as duas leituras de vetor deram 1,5. Em S5.4 o WT variou de 10,7 a 11,2 e o vetor de 1,29 a 1,42. As faixas mostram os extremos observados. Com uma leitura a dispersão é desconhecida (`null`). Há [três bibliotecas com seleções distintas](../fase5/continuidade/RHO.md) e rodadas relacionadas. As quatro tabelas não sustentam intervalos de confiança de replicação biológica ou transferência para função visual.

## Reprodução

O relatório registra os SHA-256 dos cinco CSV e interrompe o cálculo em caso de divergência. F2 descreve a reprodução de resultados de superfície conhecidos. A comparação entre tabelas de controle permanece exploratória.

```sh
python -m unittest discover -s tests/campaigns -p 'test_instruments.py' -v
python -c 'import json; from retina_campaigns.instruments import audit; print(json.dumps(audit(), ensure_ascii=False, indent=2))'
```
