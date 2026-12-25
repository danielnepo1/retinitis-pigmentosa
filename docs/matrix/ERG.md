# ERG · leitura da onda a e previsão de repetições

**F2 · Avaliação técnica retrospectiva.** Em um arquivo de exemplo animal, o mínimo do sinal entre 5 e 40 ms diferiu das marcações de onda a em **10,84643 µV e 2,225 ms** de erro absoluto médio. Para prever o próximo traçado, a referência constante em zero teve o menor erro das três alternativas. Estes resultados sustentam o teste de leitura. A resposta fisiológica da retina permanece sem calibração.

[Relatório agregado](../../manifests/matrix/erg.json) · [Leitor e métricas](../../retina_matrix/erg.py) · [Testes](../../tests/matrix/test_erg.py) · [Auditoria](AUDITORIA.md)

## Fonte e unidade de análise

O projeto [ERGAssist](https://github.com/afeola2/ERGAssist/tree/509d1f129c83d9d06df55cf3115c0ef9297d9130) publicou o [arquivo Celeris PRAC1.TXT](https://github.com/afeola2/ERGAssist/blob/509d1f129c83d9d06df55cf3115c0ef9297d9130/Example%205%20Loading%20Celeris/PRAC1.TXT) no exemplo 5. A leitura exige a edição indicada, com 623.402 bytes e SHA-256 `071fabe4e8110e91a7101c87bba0e66a7b9c7a035a9cf4aec07fd1bd6d51825f`. Preserve o arquivo original em local de acesso autorizado. O laboratório distribui apenas o resumo agregado.

A chave de ligação é a combinação de etapa numérica, canal e número do resultado. Os canais 1 e 2 têm marcas de onda a em sete etapas. Há dois resultados por canal na primeira etapa, três na segunda e um em cada uma das cinco restantes. Somam-se 20 pares de traçado e marca, em **um arquivo e zero participantes clínicos**. Cada coluna de resultado pode resumir várias aquisições. Nem os pares nem as repetições representam unidades biológicas independentes.

## Como a leitura foi conferida

1. O leitor verifica o arquivo, interpreta a tabela em Latin-1 e confere as unidades. Os valores do traçado em nV são divididos por 1.000 para compará-los com as marcas em µV. Os tempos já estão em ms. O leitor rejeita duplicatas, chaves sem par e amostragem irregular.
2. O intervalo de amostragem é 0,5 ms, equivalente a 2 kHz. A referência basal é a mediana das 40 amostras de −20 a −0,5 ms. Subtrai-se essa referência dos 81 pontos entre 0 e 40 ms, incluindo os extremos.
3. A amplitude estimada é o menor valor com sinal na janela fechada de 5 a 40 ms. Em empate, vale o primeiro mínimo. A latência é o tempo dessa amostra. A regra dispensa ajuste aos marcadores e também produz uma estimativa quando não há uma onda a nítida.
4. Comparam-se as estimativas com as marcas do próprio arquivo, dando o mesmo peso aos 20 pares. O percentil 95 do erro absoluto de latência foi **6,775 ms**, por interpolação linear. É uma descrição da distribuição desses erros, sem interpretação como intervalo de confiança.

## Previsão do próximo resultado

Ordenamos os resultados por número dentro de cada par de etapa e canal. Cada resultado depois do primeiro torna-se alvo. Isso fornece duas comparações na primeira etapa e quatro na segunda. Para cada alvo, calculamos a média dos erros absolutos nos 81 pontos de 0 a 40 ms. Cada uma das seis comparações recebe o mesmo peso na média final.

| Referência para o traçado após a correção basal | Erro absoluto médio |
|---|---:|
| Zero em toda a janela | 3,54171 µV |
| Primeiro traçado do mesmo canal e etapa | 5,74274 µV |
| Média dos traçados anteriores do mesmo canal e etapa | 4,96602 µV |

A média prévia superou o primeiro traçado, mas seu erro ficou acima do obtido com zero. O contraste cobre apenas as duas etapas com repetições. O resultado não indica ausência de atividade elétrica. As métricas de previsão do traçado e de leitura da amplitude medem tarefas diferentes.

## O que falta para testar fidelidade fisiológica

- **Referência independente.** As marcas vêm do mesmo arquivo. A espécie, a adaptação e a independência biológica não estão estabelecidas para inferência. Para validação, documentar estímulo, adaptação, eletrodos, filtros e aparelho, obter leituras independentes e medir repetibilidade. A [norma ISCEV de campo total](https://pubmed.ncbi.nlm.nih.gov/35511377/) orienta o desenho clínico. O ensaio atual não certifica conformidade.
- **Teste fora da amostra.** Para avaliar um [modelo da resposta de bastonetes](https://pubmed.ncbi.nlm.nih.gov/37738060/), separar indivíduos inteiros antes do ajuste, definir um protocolo que permita distinguir bastonetes e cones e reservar outro grupo para testar a transferência à retinose pigmentar. Comparar com zero e com a média de treino, mantendo amplitude, latência e forma de onda como desfechos distintos.
- **Localização.** Um ERG de campo total mede resposta global. Um mapa funcional sobre a retina 3D exige [medidas locais](https://pubmed.ncbi.nlm.nih.gov/22865472/) alinhadas ao OCT do mesmo olho e visita, com incerteza de registro documentada.

## Reprodução

Na raiz do projeto, o primeiro comando consulta o relatório publicado. O segundo executa os testes sintéticos e de escopo. Sem `ERG_FILE`, apenas o teste com o arquivo original é omitido.

~~~sh
python -m retina_matrix report erg
python -m unittest discover -s tests/matrix -p 'test_erg.py' -v
~~~

Para reproduzir a leitura do [arquivo original](https://raw.githubusercontent.com/afeola2/ERGAssist/509d1f129c83d9d06df55cf3115c0ef9297d9130/Example%205%20Loading%20Celeris/PRAC1.TXT), indique o caminho local sem alterar a codificação nem as quebras de linha. O teste de integração compara toda a saída com o JSON publicado.

~~~sh
export ERG_FILE=/pasta/privada/PRAC1.TXT
python -m retina_matrix run erg --erg-file "$ERG_FILE"
python -m unittest discover -s tests/matrix -p 'test_erg.py' -v
~~~
