# Evidência para as campanhas

A função `assess` em [evidence.py](../../retina_campaigns/evidence.py) verifica os arquivos da edição histórica e devolve resumo, resultados contrários, métricas com unidades, fontes e hashes. O nível **F2** indica reprodução de resultados já conhecidos. A classificação se restringe à reanálise. Não promove o modelo pesquisado para validade preditiva. As simulações têm classificação própria.

O módulo reaproveita as leituras de A–C verificadas pela versão 1, com verificações adicionais em dados agregados. Para comparações de valores tabulados adota tolerância absoluta de 10⁻⁸. A alteração de uma entrada congelada interrompe o cálculo. Os arquivos adicionais têm seus hashes definidos no módulo, a partir da cópia `855a66f205cfa989ec3143350c77e8f6523439ee`. O avaliador não baixa dados nem altera arquivos de referência.

## O que cada missão consegue testar

| Missão | Medida e controles | Limite |
|---|---|---|
| [A · Rodopsina](../lab/rho.md) | MAE de [superfície de Roushar](../../resultados/fase4/rho/predicoes.csv) por posição, com 119 trocas em 86 posições. Cada posição tem peso igual. M3 dá 0,10808 e S 0,10962 em log₁₀ de fluorescência. Em [Scott](../../resultados/fase5_ext/rho/predicoes.csv), as 20 posições de transferência não aparecem nas 33 de treino. MAE de 0,26860 para a média e 0,44945 para M3, em razão WT. | Erros de previsões congeladas. Em Scott, 9 de 23 trocas com tráfego alto tiveram sinal baixo. Não substitui o teste primário de Chen. Light, Dark e abundância aguardam S02 final. |
| [B · Energia](../lab/energia.md) | Razões de médias do braço de teste e do basal RCS de [Feng](../../resultados/fase5/metabolismo/feng_grupos.csv). O erro ao antecipar ATP pela razão de NAD+ foi 0,73772 contra 0,48774 da constante. O intervalo do ganho em P4 inclui zero. | A análise separa retina de rato, bastonetes, cones e retina murina total. Não há identificação por animal entre os ensaios de Feng. |
| [C · Glia](../lab/glia.md) | Nas [frações de Lee](../../resultados/fase5/glia/prox1_perfis.csv), cada arquivo recebe o mesmo peso. Calcula-se a mudança de d0 a d4 da diferença entre grupos. SMART dá −0,354 ponto percentual para ciclo e +4,037 para progenitor. | Os perfis não contam como animais. Sobrevivência e integração podem explicar os mesmos contrastes de acuidade no diagnóstico algébrico. |
| [D · Integração](../fase5/continuidade/ENERGIA.md) | Em quatro [condições de explante](../../resultados/fase5_ext/energia/marcadores.csv), usar ATP tecidual para prever o marcador Arr3 resultou em MAE de 0,52538 contra 0,48736 para a razão constante 1. Cada condição recebe um voto. | Denominador comum e sem pareamento individual demonstrado. A leitura é exploratória e a omissão de FCCP inverte a ordem. Os [limites de PIONEER](../../resultados/fase5_ext/clinica/limites.csv) permitem associação funcional nos dois sentidos. |

A campanha D indica quais conexões admitem comparação descritiva e quais permanecem bloqueadas. Não há ligação causal automática entre os três modelos. Um estudo exigiria dados na mesma unidade e contexto para testar uma relação desse tipo.

## Mapa de IDUA

`regions()` retorna as [medianas de CPM por região](../../resultados/fase5_ext/liso/regioes.csv) de EPR saudável em GSE220155, quatro doadores, filtro de pelo menos 20 núcleos por região. Mácula tem 19,50431185 CPM e periferia temporal 42,17902755 CPM. Não há estimativa contínua por célula, meia-vida ou atividade enzimática.

O [contraste pareado por doador](../../resultados/fase5_ext/liso/contrastes.csv) usa uma pseudocontagem de 1 CPM. A mediana do log₂ da razão mácula/periferia muda de −2,58539 a +0,82362 quando a exigência aumenta de 20 para 50 núcleos e restam três pares. Dividir as duas medianas regionais da imagem não reproduz esse contraste. [Limitações de cobertura e interpretação](../fase5/continuidade/LISOSSOMOS.md).

## Busca bibliográfica

`library(query)` reúne em memória [a base original](../../dados/publicacoes.csv) e [sua expansão](../../literatura/indice.csv) pelo PMID, após verificar hashes. A união contém 26.169 registros. As vinte publicações marcadas como retratadas em qualquer fonte ficam fora dos resultados. Um registro marcado como preprint segue sinalizado. A ordenação usa o ano editorial do índice e depois o PMID, em ordem decrescente.

A consulta local aceita até 120 caracteres e retorna até 30 registros. Busca simultaneamente os termos normalizados sem acentos em títulos, autores iniciais, revistas, PMIDs, DOIs, ano, símbolos e temas. Há equivalências para termos como rodopsina e bastonetes. O índice é uma fotografia da revisão depositada. Consulte o PMID e os direitos da versão na fonte primária antes de incluir qualquer evidência nova. A [nota bibliográfica](../../literatura/README.md) explica duplicações entre versões de uma publicação.

Para reproduzir as verificações a partir da raiz, execute o comando abaixo.

~~~sh
python -m unittest discover -s tests/campaigns -p 'test_evidence.py' -v
~~~
