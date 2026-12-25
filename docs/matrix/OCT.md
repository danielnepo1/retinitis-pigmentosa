# OCT · interpolação de cortes ocultos e segmentação em TIFFs reais

**F2 · Avaliação retrospectiva por volume em pixels.** O ensaio usa cortes saudáveis do estudo OCT5k. Mede a capacidade de reconstruir o contorno em um índice intermediário da sequência. A leitura é técnica, sem registro anatômico tridimensional verificado, calibração em µm ou validação em retinose pigmentar. Não há chave que comprove que cada volume pertence a uma pessoa diferente.

[Relatório manual agregado](../../manifests/matrix/oct.json) · [Relatório automático agregado](../../manifests/matrix/oct_auto.json) · [Geometria](../../retina_matrix/oct.py) · [Segmentação](../../retina_matrix/automatic.py)

## Dados e direitos

- Arikan et al., [OCT5k](https://doi.org/10.1038/s41597-024-04259-z), [UCL versão 4](https://doi.org/10.5522/04/22128671.v4). A [ficha pública](https://api.figshare.com/v2/articles/22128671) informa licença CC0 para o arquivo de anotações `OCT5k.zip`, tamanho de 50.785.615 bytes e MD5 `e3480fb94728c8481ad20ebd54ed8e7e`. A cópia obtida conferiu. O módulo verifica o SHA-256 integral `ae61b43b11c51f39a755b3b63ba4a6353adb99b1e581792c360caa6740df2611` antes de abrir o ZIP em memória.
- Rasti, Rabbani, Mehridehnavi e Hajizadeh, [Macular OCT Classification Using a Multi-Scale Convolutional Neural Network Ensemble](https://doi.org/10.1109/TMI.2017.2780115), Noor Eye Hospital, Teerã. As [imagens originais](https://sites.google.com/site/hosseinrabbanikhorasgani/available-datasets/dataset-for-oct-classification-50-normal-48-amd-50-dme) são uma fonte distinta. Empregamos a edição antiga indicada pelo caderno `Prepare_Images_Download.ipynb` do OCT5k. O SHA-256 do pacote RAR obtido foi `da9229443c0601c6ed66d67ceebe39c5edc78762ec5e54d4917105ee635a5d11`. Não presumir que o CC0 das anotações autoriza redistribuir as imagens. Usar apenas em ambiente autorizado. Nenhuma imagem, caminho de exame ou contorno individual acompanha estes resultados no Git.
- A tabela `Scripts/paths/manual_paths.csv` vincula os cinco traçados de cada avaliador ao TIFF original. A leitura cruza diretório, identificador do volume, pasta de aquisição e número de corte com todos os arquivos de fronteiras. O algoritmo ordena pelo número inteiro após “Image”. Cada sequência contém todos os índices entre 1 e o máximo. Os 530 cortes têm 1.590 arquivos de contornos manuais. O subconjunto automático **fornecido pelo OCT5k** é de outros volumes e não permite essa comparação direta. Nosso segundo ensaio extrai as duas bordas externas a partir dos TIFFs correspondentes.
- A preparação indicada em OCT5k ajusta as imagens para 512 × 512 pixels. Os 275 TIFFs de entrada decodificados aqui têm 496 × 512 pixels em largura × altura. O módulo redimensiona com interpolação bilinear em ponto flutuante pelo Pillow. Variações de arredondamento frente ao redimensionamento de referência com OpenCV são possíveis. A resolução óptica citada na fonte não estabelece o tamanho físico de um pixel dessa grade. A distância entre cortes, a orientação por olho e o alinhamento espacial não foram confirmados. A vista empilhada usa uma coordenada ordinal e duas coordenadas em pixels da imagem. Nenhum volume em mm³ é estimado.

## Experimento 1 · referência manual

Usamos todos os 20 volumes saudáveis. Há doze de 19 cortes, dois de 25, três de 31, um de 37 e dois de 61. As bordas seguem a ordem ILM, OPL, IS-OS, IBRPE e OBRPE. O alvo primário é a diferença axial **OBRPE − ILM** na mesma coluna. Não traduzir essa distância em contagem de fotorreceptores.

1. Conferir em cada CSV o cabeçalho, as 512 abscissas, a finitude e a faixa da grade. Para uma dada coluna, remover a contribuição de um avaliador se houver coordenada de borda zero ou cruzamento das superfícies. Foram 2.048 colunas de zero em quatro traçados de primeiro corte e 108 colunas com cruzamento. O consenso é a mediana dos avaliadores elegíveis por fronteira. Exigimos ao menos dois. Restou uma coluna oculta sem consenso, excluída da métrica contra consenso. A ausência de uma âncora válida suspenderia a reconstrução.
2. Manter os cortes 1, 3, 5 e demais ímpares como **275 âncoras**. Reservar todos os 255 cortes internos pares, antes de observar erros. A vista usa índices iniciados em zero, então seu campo `hidden` começa em 1. São 130.559 colunas ocultas avaliáveis contra o consenso. Nunca usar uma anotação oculta como substituta de uma âncora.
3. Comparar a média das duas âncoras adjacentes com spline cúbica natural ao longo do índice do corte. Antes da spline, estimar âncoras suavizadas por mínimos quadrados com penalidade α sobre a soma dos quadrados das segundas diferenças. Candidatos 0, 0,05, 0,5 e 5. Para cada uma de cinco divisões de quatro volumes, escolher α pelo menor erro médio nos outros 16 volumes. A permutação parte dos códigos locais ordenados e da semente 30219 em NumPy PCG64. O empate favorece menor α. Todas as divisões escolheram zero. Limitar previsões à grade e garantir ordem com máximo acumulado. Esse ajuste geométrico afetou 18 colunas da spline.
4. Calcular o erro absoluto médio (MAE) nos cortes ocultos por volume e depois dar um voto a cada volume. Viés é previsto menos observado. O P95 agrega com igual peso os percentis 95 de erro absoluto calculados dentro de cada volume. Para o ganho, reamostrar 10.000 vezes as diferenças pareadas por volume, semente 30220. Os percentis 2,5 e 97,5 descrevem incerteza condicional às previsões e à hipótese de independência entre volumes. As colunas de uma imagem e os cortes de um volume não são réplicas independentes.

| Medida em pixels | Linear | Spline |
|---|---:|---:|
| MAE da distância | 1,436145 | 1,355908 |
| Viés | −0,027429 | +0,010475 |
| Média dos P95 | 3,975000 | 3,576156 |
| MAE da ILM | 6,632055 | 6,821731 |
| MAE da OBRPE | 6,510211 | 6,739209 |
| MAE da distância frente ao avaliador 1 | 1,684816 | 1,597251 |
| MAE da distância frente ao avaliador 2 | 1,667058 | 1,581442 |
| MAE da distância frente ao avaliador 3 | 1,496749 | 1,457324 |

O ganho médio linear menos spline foi +0,080237 px, intervalo condicional de 95% entre +0,027187 e +0,134153 px. A diferença absoluta média entre pares de avaliadores para a distância foi 1,3554 px. Essa discordância entre traçados da mesma imagem não quantifica a repetibilidade de novas aquisições. **A spline piorou o erro de posição das cinco fronteiras.** Deslocamentos comuns podem se cancelar ao subtrair duas coordenadas. Não há evidência de superioridade geral do método nem margem de relevância física estabelecida.

A vista agregada preserva os índices dos 12 volumes de 19 cortes. Resume quatro colunas consecutivas por ponto, resultando em 128 pontos. O erro absoluto é calculado **antes** de agregar as colunas e os volumes. A média é uma ilustração estatística sem alinhamento foveal ou garantia de anatomia individual. O resultado numérico principal usa 512 colunas nos 20 volumes. As âncoras copiadas têm erro zero na vista manual e ficam fora da avaliação dos cortes ocultos.

## Experimento 2 · segmentação automática nas âncoras

O módulo exige os 530 caminhos da edição antiga. Para conferir a coleção, aplica SHA-256 separadamente a cada TIFF e concatena os resumos binários em ordem crescente de número de volume e corte. O SHA-256 dessa concatenação fica em `images_sha256`. Repete-se a verificação nas âncoras em `anchors_sha256`. Só as 275 âncoras passam ao decodificador. As 255 imagens dos alvos permanecem fora de normalização, segmentação, seleção de parâmetros e predição. O avaliador usa seus contornos de referência.

O método inicial normaliza cada imagem entre os quantis 2% e 99,75%, aplica filtro gaussiano e calcula contrastes em blocos de quatro colunas. A programação dinâmica escolhe um caminho axial de contraste descendente para OBRPE, com salto de até seis pixels por bloco e penalização quadrática. Um segundo caminho ascendente para ILM exige sinal baixo no vítreo e separação de 20 a 165 px. Todos esses valores são escolhas algorítmicas na grade redimensionada. O segmentador não recebe as anotações. Repetimos a interpolação com os mesmos parâmetros selecionados nos outros volumes da avaliação manual.

| MAE da distância em px | Âncoras segmentadas | Ocultos por linear | Ocultos por spline |
|---|---:|---:|---:|
| Segmentador inicial | 5,615945 | 5,075402 | 5,064236 |
| Sensibilidade posterior | 1,490491 | 1,768653 | 1,634573 |

A degradação frente às âncoras manuais para spline foi +3,708328 px, intervalo condicional de 95% entre 0,784973 e 8,551422. Encontramos erros grandes em cortes com picos de intensidade perto do topo e confusão entre bandas. Nenhum desses volumes foi retirado.

**Sensibilidade posterior.** Após examinar os erros, incluímos no escore da borda externa o apoio de uma borda interna de sinal oposto 35 a 115 px acima. A revisão reduziu o erro neste conjunto. A diferença frente à referência manual da spline ainda foi +0,278665 px, intervalo descritivo de 0,185810 a 0,381018. O resultado é exploratório porque a alteração foi motivada pelos erros observados. É indispensável testá-la em nova amostra antes de adoção. A falta de registro físico entre quadros, artefatos da aquisição e as dimensões das imagens limitam a extrapolação.

## Reprodução

Usamos CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 e Pillow 13.0.0. Em uma pasta privada, obtenha o [ZIP de anotações](https://ndownloader.figshare.com/files/44436359) da UCL. Para o segundo experimento, obtenha a edição antiga de Rasti conforme as condições do detentor. Preserve a árvore `Macular-Dataset-R.Rasti_old` e os nomes relativos da coluna 2 de `manual_paths.csv`. A variável `RASTI_ROOT` indica a pasta que contém essa árvore. O pacote de código não baixa nem distribui exames. Os ensaios com dados originais são opcionais para os testes de software.

~~~sh
export OCT5K_ZIP=/pasta/privada/OCT5k.zip
export RASTI_ROOT=/pasta/privada/originais
python -m retina_matrix.oct "$OCT5K_ZIP" | cmp - manifests/matrix/oct.json
python -m retina_matrix.automatic "$OCT5K_ZIP" "$RASTI_ROOT" | cmp - manifests/matrix/oct_auto.json
python -m unittest discover -s tests/matrix -p 'test_oct*.py' -v
~~~

Os testes substituem respostas de uma divisão e verificam que o ajuste daquela mesma divisão e as previsões permanecem inalterados. Há testes de superfícies conhecidas, leitura corrompida, cruzamentos, valores ausentes, identidade dos arquivos, isolamento dos cortes ocultos e reprodução integral. Para examinar um volume individual apenas localmente, use os códigos retornados por `retina_matrix.oct.volumes` e as funções `outer_view` dos dois módulos. Na avaliação automática, a opção `paired=True` seleciona a revisão exploratória. Não exporte vistas individuais ou identificadores sem autorização específica.

## Tabela local por volume

O [comando de revisão](../../retina_matrix/volumes.py) escreve CSV na saída padrão. A versão manual produz 40 linhas de dados. A opção `--originals` produz 160 linhas, incluindo os dois segmentadores e seus erros nas âncoras. Os códigos locais permitem vincular as linhas ao exame. Mantenha a saída em ambiente autorizado, fora do repositório e dos relatórios públicos. A tabela não tem rota HTTP.

~~~sh
python -m retina_matrix.volumes "$OCT5K_ZIP"
python -m retina_matrix.volumes "$OCT5K_ZIP" --originals "$RASTI_ROOT"
python -m unittest discover -s tests/matrix -p 'test_volumes.py' -v
~~~

- `volume` identifica a unidade reservada. `fold` indica seu grupo de teste, com quatro volumes por grupo. O ajuste de `alpha` para spline usa os outros 16 volumes, com anotações manuais. Os modos `manual`, `auto` e `paired` compartilham essa escolha. O último é exploratório.
- `linear` e `spline` avaliam os cortes ocultos. `anchors` mede a segmentação dos próprios cortes visíveis. `cuts`, `columns` e `evaluable` contam cortes, colunas totais e colunas com consenso. São 130.559 de 130.560 colunas ocultas por método. `projected` conta colunas retificadas durante a interpolação.
- `reference_px` e `prediction_px` são as médias das distâncias OBRPE − ILM nas mesmas colunas avaliáveis. O erro por coluna é previsão menos referência. A tabela informa erro absoluto médio, viés e percentil 95 do erro absoluto em pixels. Cada fronteira disponível recebe ainda seu próprio erro absoluto médio e percentil 95. Campos vazios indicam medidas inaplicáveis.
- `grader_*_mae_px` compara a distância prevista com cada avaliador nas colunas válidas dele. `manual_mae_px` usa o interpolador correspondente com âncoras manuais. `degradation_px` subtrai essa referência do erro do modo da linha. Um valor positivo indica piora.

Antes de emitir o CSV, o comando verifica os hashes das fontes usadas e dos relatórios, a cobertura dos grupos, as contagens de colunas e a concordância das médias de erro e viés com os agregados publicados. Para reproduzir essas médias dê o mesmo peso a cada volume, separando modos e métodos.

## Incerteza na região selecionada

Na vista e na tabela de cortes, a diferença entre leitores é calculada por coluna como a média das diferenças absolutas de espessura entre todos os pares de avaliadores disponíveis. São usados apenas pares com ambos os traçados válidos. A seguir, são formados os blocos de quatro colunas. A tabela de cortes pondera cada bloco pelo número de colunas com consenso. A medida global de discordância entre pares usa a média por par e depois por volume. As duas formas de agregação podem diferir onde faltam traçados. Nenhuma delas quantifica o erro de uma nova aquisição.

Os relatórios publicam também `border_p95`, a média dos percentis 95 do erro de localização por volume, na ordem das fronteiras. Para ILM, os valores são 20,200 px com o interpolador linear e 19,727 px com a spline. Neste subconjunto as médias de erro de posição aumentaram com a spline, enquanto os percentis 95 médios diminuíram. Avalie a métrica adequada à finalidade antes de escolher o método.
