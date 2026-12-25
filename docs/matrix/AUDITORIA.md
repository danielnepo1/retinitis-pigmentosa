# Matrix 3.0 · Auditoria técnica

**Os sete relatórios foram reproduzidos na bancada de desenvolvimento.** Cada saída de `release.compute` coincidiu, após serialização canônica e cálculo de SHA-256, com o JSON correspondente em [manifests/matrix](../../manifests/matrix). O ensaio incluiu o ZIP OCT5k v4, as imagens Rasti e o arquivo de exemplo Celeris. A reprodução verifica a execução com as mesmas entradas. A validade para outra pessoa, população, doença ou aparelho continua em aberto.

A conferência adicional abaixo usou contas separadas do código de produção. A revisão incidiu principalmente em OCT, energia, RHO, validação de reservas e inventário. Para tecido e progressão, esta auditoria verificou a reprodução computacional das saídas. Não realizou uma segunda extração das fontes desses dois módulos.

## Conferência de resultados

| Ensaio | Cálculo de conferência | Resultado |
|---|---|---|
| [OCT manual](OCT.md) | Leitura direta de 1.590 CSVs no ZIP, exclusão dos traçados com cruzamento ou zero por coluna, mediana com ao menos dois leitores, interpolação linear entre os dois vizinhos e média dos erros absolutos por volume | MAE da distância OBRPE − ILM de 1,436145 px em 255 cortes ocultos de 20 volumes |
| [RHO](RHO.md) | Leitura direta dos [pares](../../resultados/fase5/rho/pares.csv), separação por posição e ajuste ridge por mínimos quadrados com linhas adicionais de penalização. Cada posição recebeu peso igual no erro final | 653 trocas de treino em 47 posições e 102 trocas de teste em 74 posições disjuntas. MAE de 0,399835 para B e 0,421316 para A em log₂ |
| [Energia](../../manifests/matrix/energy.json) | Integração trapezoidal do erro absoluto nas curvas pós-basais do relatório, dividida pela duração de cada janela | Sem lactato, MAE de 0,013383 ns para o modelo e 0,013624 ns para WT alinhado. Com lactato, 0,086341 e 0,086260 ns, respectivamente |
| [ERG](../../manifests/matrix/erg.json) | A partir dos traçados lidos em µV, subtração da mediana nos 20 ms anteriores ao estímulo e procura do mínimo entre 5 e 40 ms. Comparação com 20 marcas do arquivo | MAE de 10,84643 µV e 2,225 ms em sete níveis do mesmo arquivo animal |

### Interpretação e risco de vazamento

- **OCT.** A função de seleção recebe apenas perdas de treino de cada dobra. A segmentação decodifica somente 275 imagens de referência. Os bytes das demais entram na verificação da coleção. O visualizador permite inspecionar os alvos após a análise. Uma revisão de algoritmo motivada por essa inspeção exige nova reserva para confirmação. O identificador de volume não garante independência entre pessoas. A ausência da escala física impede interpretar pixels como micrômetros.
- **Geometria.** Na reprodução, a spline manual reduziu o MAE da distância para 1,355908 px e aumentou o MAE de cada uma das cinco fronteiras. Deslocamentos comuns às duas fronteiras podem se cancelar na distância. A spline sobre âncoras automáticas teve erro de 5,064236 px. A versão exploratória alcançou 1,634573 px após exame dos erros. Esses números não validam a posição absoluta das camadas.
- **RHO.** A transferência reserva posições inteiras, inclusive quando há entradas ausentes no desenvolvimento. A previsão usa medições de superfície como covariáveis. Acrescentar a resposta a YC-001 elevou o erro de transferência nesta amostra. O intervalo do ganho inclui zero. A análise é retrospectiva e não prevê função visual.
- **Energia.** A previsão usa o basal de P23H/+ e a curva média WT. A resposta pós-basal P23H/+ serve à pontuação. Com lactato, a leitura alternativa pelo centro da banda inverte a ordem entre o modelo e a média WT alinhada. A diferença é sensível à digitalização. A unidade é o tempo de vida da fluorescência. Faltam séries individuais vinculadas por animal e controles para inferir concentração de ATP.
- **ERG.** As seis repetições compartilham canais e estímulos. A previsão constante zero teve menor erro que usar a média prévia nesse exemplo. As marcações do aparelho não constituem uma avaliação clínica independente.
- **Convenção de viés.** Um valor positivo indica superestimação em OCT e energia. Em RHO, progressão e no avaliador de reservas, indica subestimação. Inverta uma das convenções antes de comparar o sentido dos resíduos.

## Integridade da reserva

Os testes de regressão empregaram dados sintéticos e bancos temporários. A auditoria inicial identificou reutilização por mudança do nome do estudo e leitura de um parecer de aprovação sem resultado. Após as correções, repetimos as tentativas e confirmamos os seguintes bloqueios.

- Repetir uma reserva no mesmo banco por nome do estudo, hash da fonte ou compromisso dos alvos.
- Trocar um valor do desfecho entre o compromisso e a pontuação.
- Incluir uma aprovação diretamente no banco sem pontuação e sem revisão técnica.
- Remover um arquivo da lista de revisão do inventário em memória.

O compromisso dos alvos depende das observações ordenadas por amostra. O custodiante deve manter identificadores estáveis, registrar a fonte real, separar os acessos aos dados e preservar o histórico fora da área de publicação. O SQLite verifica a consistência dentro do banco consultado. Uma cópia restaurada, um banco novo ou uma reescrita completa por quem controla os arquivos exige controle externo. Os hashes locais não comprovam autorização, autoria ou independência biológica. A revisão por identificador de usuário depende da gestão das contas do sistema.

## Como repetir

Execute na raiz, no ambiente da versão e com os caminhos das três fontes autorizadas definidos. O modo estrito falha se uma delas faltar.

~~~sh
python -m retina_matrix verify --require-all \
  --oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE"
python -m unittest discover -s tests/matrix -v
~~~

A saída de verificação deve listar os sete ensaios recalculados e nenhuma omissão. Para comparar edições, preserve uma cópia confiável do [inventário](../../manifests/matrix/release.json) e da revisão do código. Reproduzir os relatórios não reabre nem consome uma reserva prospectiva.
