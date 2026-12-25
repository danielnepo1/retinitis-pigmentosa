# USH2A · verificação sintética da progressão estrutural

**F1 · Acesso clínico bloqueado.** Nenhum participante real foi analisado. O [protocolo local RUSH2A](../fase4/PROTOCOLOS/RUSH2A.md) permanece congelado. O programa gera dados artificiais exclusivamente para exercitar os cálculos, as condições de exclusão e os testes de integridade do software.

A pergunta de pesquisa é se a sensibilidade média em pontos de transição da perimetria estática basal acrescenta informação para prever a área da zona elipsoide (EZ) em OCT aos 48 meses. Uma estimativa de área em mm² não determina a visão, o efeito de uma intervenção ou um prognóstico individual.

## Reproduzir

~~~sh
python -m retina_matrix.progression
python -m unittest discover -s tests/matrix -p test_progression.py -v
~~~

A [interface](../../retina_matrix/progression.py) expõe apenas `report()`, sem parâmetros de entrada. O relatório compara os hashes do protocolo e do [contrato da Fase 4](../../scripts/fase4/rush_contract.py) à revisão esperada e gera os casos internamente. O [registro de referência](../../manifests/matrix/progression.json) contém agregados de teste, com `synthetic=true`, `clinical_n=0` e `eligible=false`. Não há importação de registros clínicos ou opção para suspender o bloqueio.

## Como funciona o exercício

A grade didática tem seis locais internos com dois vizinhos periféricos cada, além de um centro duplicado. São 20 leituras em 19 locais por repetição. A geometria é inventada e a média global é a média aritmética dos 19 locais. A grade oficial, o dicionário e as convenções do estudo permanecem ausentes. O gerador usa a semente 3048 e impõe a relação entre o valor estrutural posterior, a área inicial e o nível dos locais internos, com ruído e piso em zero. Por construção, o preditor adicional pode reduzir o erro. O [teste de controle](../../tests/matrix/test_progression.py) substitui a resposta artificial pela persistência exata e confirma que o ganho desaparece.

1. Conferir os critérios de inclusão artificiais e exigir o indicador original de olho. Nunca escolher o olho pelo resultado. A janela é a visita nominal de 48 meses até seis meses antes ou depois. Entre visitas da mesma pessoa e olho, ordenar pela distância ao mês 48, com desempate lexicográfico do identificador. Exigir áreas graduáveis em mm².
2. Calcular a média do centro dentro de cada repetição antes da média das duas ou três repetições válidas. A confiabilidade deve ser no máximo 30, com grade, completude e aprovação explícitas. Na análise de sensibilidade, exigir as três repetições e registro de falsos positivos abaixo de 15%. Pontos com censura sem dicionário bloqueiam a análise do caso.
3. Aplicar a regra do contrato por pessoa artificial, com sensibilidade basal de pelo menos 8 dB e queda periférica de pelo menos 7 dB. Selecionar frações qualificadoras em ordem decrescente e preservar grupos empatados até atingir cinco locais ou mais. A função de seleção dos pontos não recebe o resultado OCT futuro.
4. Exigir pelo menos 50 casos completos e dez em cada uma das cinco partições de teste. Usar as mesmas partições por pessoa nos três modelos, com semente 4702 sobre as chaves ordenadas. P mantém a área basal. B usa intercepto, área inicial e sensibilidade média. A acrescenta a média da transição. Os parâmetros de padronização e regressão por mínimos quadrados vêm exclusivamente do treino. Uma matriz singular bloqueia a comparação.
5. Reportar erros absolutos médios fora da partição de treino, viés observado menos previsto, intercepto e inclinação de observado contra previsto, dispersão das previsões e extrapolações negativas. O relatório apresenta diferenças **A − B e A − P**, em que valores negativos favorecem A. Cada intervalo percentil de 95% usa 2.000 reamostragens condicionais pareadas de pessoas artificiais, semente 4702. Mantêm-se fixas as previsões e as partições.
6. Repetir a pontuação com piso zero, sem apagar previsões negativas da avaliação primária. Descrever os subgrupos de EZ inicial em torno de 3 mm² e sensibilidade global em torno de 4 dB, assim como os quartis de EZ determinados em cada treino. Comparar disponíveis e excluídos após a escolha do olho com os denominadores disponíveis de cada variável. A simulação não representa limites superiores de equipamentos clínicos, cirurgia, catarata ou edema.

| Fluxo do gerador | Principal | Sensibilidade |
|---|---:|---:|
| Casos artificiais criados | 84 | 84 |
| Elegíveis | 82 | 82 |
| Olho indicado e vinculado | 81 | 81 |
| Repetições de qualidade | 79 | 66 |
| Transição disponível | 78 | 65 |
| OCT basal válido | 77 | 64 |
| Seguimento presente e graduável | 75 | 62 |
| Dentro da janela e completos | 74 | 61 |

Os testes conferem o centro duplicado, os limiares inclusivos, a unidade física, o desempate por visita, a censura, a insuficiência amostral e a singularidade. Alterar os desfechos de uma partição em uma cópia artificial preserva as previsões dessa partição, a alocação dos casos e as faixas basais.

## O que impede validação real

Uma aplicação futura exigiria governança, autorização documentada, termos aplicáveis, determinação ética formal e armazenamento protegido, com revisão independente. É preciso conferir a grade de locais, o mapeamento dos limiares, a repetição central, a adjacência periférica e a censura junto ao custodiante. Os denominadores publicados precisam ser reconciliados antes dos cálculos. Nenhum deles foi usado como quantidade artificial de casos completos. Mesmo após acesso legítimo, o plano prevê validação interna por pessoas. A replicação externa requer uma coorte distinta e outro protocolo.

[Pendências documentadas](../fase5/continuidade/PENDENCIAS_ACESSO.md) · [Estudo de sobreposição topográfica](https://pubmed.ncbi.nlm.nih.gov/42986169/)
