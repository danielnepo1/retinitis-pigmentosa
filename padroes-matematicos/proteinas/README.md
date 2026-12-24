# Rodopsina humana · estrutura, tráfego e estabilidade

**H04 e M03.** Nos ensaios celulares, a mudança química de um aminoácido teve, em média, uma penalidade maior de tráfego quando ele mantinha mais contatos na estrutura da rodopsina. A associação foi modesta e sensível ao controle estatístico. **Adicionar os contatos não melhorou de forma conclusiva a previsão em outro estudo.** Ainda falta medir se a estabilidade prediz função visual duradoura.

Esta análise usa 6.612 trocas possíveis na proteína humana RHO, 19 alternativas em cada uma das 348 posições. Muitas exigiriam mais de uma mudança no DNA. A unidade aqui é uma substituição de aminoácido testada em células. Frequência de mutações naturais e número de pacientes são outras medidas.

## Três verificações da hipótese

1. **Tráfego e patogenicidade podem divergir.** No recorte histórico do ClinVar usado no suplemento de Manian e colaboradores, 40 de 115 trocas rotuladas como patogênicas tinham escore composto de tráfego ≥ 0,70. As sete classificadas como benignas ficaram acima ou no limiar. Entre variantes da classe mecanística 1, todas as 13 ficaram ≥ 0,70, assim como 10 das 51 da classe 2 pura. São grupos selecionados, com sobreposição entre classificações. O corte de 0,70 é descritivo e não reclassifica variantes. O campo de origem é `ClinVar_one_star_in_same_pos_aa`, que agrega por aminoácido e não restringe o fenótipo a RP. [Controles](controles.csv)
2. **O sinal celular pode ser reproduzido.** Nas 119 trocas comuns aos estudos de Manian e Roushar, a correlação de Spearman entre o escore composto e a intensidade de superfície basal foi 0,850. A de Pearson foi 0,933 na escala original e 0,972 após o logaritmo decimal da intensidade, reproduzindo o valor arredondado da figura 2C de Manian. Também verificamos relação inversa com o marcador de estresse do retículo endoplasmático em 38 variantes únicas da figura 4 do mesmo artigo, com ρ de −0,782. [Resumo](resumo.json)
3. **Uma estimativa de energia ainda não resolveu a previsão.** Usamos diferenças de energia de dobramento já publicadas por McKee e colaboradores e o tráfego basal medido por Manian. O objetivo foi prever a razão de expressão na superfície com e sem 9-cis-retinal no estudo de McKee. Retiramos uma posição inteira de cada vez. O modelo básico incluiu tráfego e seu quadrado. O ampliado acrescentou o ΔΔG publicado, em unidades do modelo Rosetta. Em TM2, com 343 trocas, o ganho de ρ foi −0,018, IC de 95% de −0,054 a +0,013. Em TM7, com 317, foi −0,027, IC de −0,064 a +0,002. A energia é prevista. Faltam medidas diretas da estabilidade e da sobrevivência dos fotorreceptores. [Resultados e erros](energia.csv)

Esse último teste também ilustra o alcance limitado do marcador. Na [investigação de P23H em modelos experimentais](https://pubmed.ncbi.nlm.nih.gov/28065882/), melhor tráfego com metformina coexistiu com instabilidade e piora da degeneração. As substâncias e os desfechos diferem entre trabalhos. Não há recomendação de tratamento.

## A posição no espaço acrescenta informação?

Usamos o escore composto publicado, em que valores menores indicam pior tráfego celular. A tabela suplementar tem 6.612 escores compostos, dos quais 6.340 contêm valores de ambos os métodos individuais após os filtros dos autores. Os totais por região abaixo incluem toda a cadeia.

| Região segundo UniProt | Posições | Trocas | Média do escore | Escore < 0,70 |
|---|---:|---:|---:|---:|
| Externa ou intradiscal | 89 | 1.691 | 0,780 | 553 |
| Transmembrana | 161 | 3.059 | 0,913 | 473 |
| Citoplasmática | 98 | 1.862 | 1,035 | 23 |

[Contagens completas](regioes.csv) · [Dados de origem](fontes.tsv)

Para cada posição, calculamos a média de tráfego das cinco trocas quimicamente mais próximas menos a das cinco mais distantes segundo Grantham, incluindo empates nos cortes. Uma diferença positiva significa que as trocas mais distintas prejudicaram mais o tráfego. Chamamos essa diferença de **penalidade química**.

Ligamos posições com carbonos alfa a até 10 Å de distância e separadas por mais de seis posições na sequência. Excluímos a posição inicial, posições ausentes ou não correspondentes à referência e, em AlphaFold, posições com pLDDT abaixo de 70. O grafo de 5W0P usa a cadeia A de uma estrutura experimental modificada em complexo com arrestina, restrita à rodopsina e a resíduos correspondentes à referência. A outra geometria é prevista. As duas usam os mesmos escores celulares.

| Estrutura | Posições | Pares | Correlação ajustada entre contatos e penalidade | q | I de Moran do tráfego | q |
|---|---:|---:|---:|---:|---:|---:|
| 5W0P | 331 | 1.168 | 0,198 | 0,00390 | 0,179 | 0,00028 |
| AlphaFold v6 | 313 | 1.278 | 0,205 | 0,00390 | 0,168 | 0,00028 |

A correlação é de Pearson após centrar as variáveis em cada grupo com mesmo aminoácido de referência e uma das três regiões topológicas. O I de Moran mede a semelhança entre vizinhos no grafo, usando a média de tráfego residual por posição e adjacência binária. O teste permuta posições inteiras dentro desses grupos. Mantém o grafo e as 19 trocas de uma posição juntas. Fizemos 100.000 permutações por estrutura. O valor de p bilateral é o dobro da menor cauda com correção de uma unidade, limitado a 1. Os quatro testes receberam correção de Benjamini–Hochberg. As distâncias de 8 e 12 Å servem como análise de sensibilidade sem testes adicionais. [Resultados em três distâncias](contatos.csv)

**Um controle mais exigente mudou a interpretação.** Ao preservar cada um dos 15 segmentos contíguos separadamente, além do aminoácido, sobraram 246 posições permutáveis em 5W0P e 230 em AlphaFold. Na nova família de quatro testes, o I de Moran perdeu suporte estatístico nas duas estruturas, com q de 0,111. A relação entre contatos e penalidade permaneceu próxima do limiar, com r de 0,212 e 0,226 e q de 0,0486 em ambos. O resultado depende da forma de definir a vizinhança e de controlar a região. Não sustenta uma regra universal. [Controle por segmento](segmentos.csv)

## Teste de previsão fora das posições de treinamento

Comparamos dois modelos de regressão ridge, com intercepto livre, variáveis padronizadas exclusivamente no treino e penalização fixa de 1. O primeiro usa identidades de aminoácidos, região, distância de Grantham, diferenças absolutas de hidropatia e carga formal simplificada, e interações dessas três diferenças com a região. Codificamos K/R como +1 e D/E como −1, demais como 0. O segundo acrescenta o número de contatos e suas interações com as três diferenças.

Na validação interna, omitimos um segmento inteiro por vez. Para prever os dados de Roushar, excluímos do treino **todas as trocas em qualquer posição desse estudo**. Usamos apenas a interseção com cada geometria.

| Estrutura e avaliação | Trocas | Posições | ρ básico | ρ com contatos | Ganho de ρ e IC de 95% |
|---|---:|---:|---:|---:|---:|
| 5W0P, segmentos omitidos | 6.289 | 331 | 0,333 | 0,345 | +0,012 |
| 5W0P, Roushar | 108 | 81 | 0,359 | 0,391 | +0,032 [−0,027 a +0,087] |
| AlphaFold, segmentos omitidos | 5.947 | 313 | 0,340 | 0,366 | +0,026 |
| AlphaFold, Roushar | 104 | 77 | 0,286 | 0,325 | +0,039 [−0,042 a +0,118] |

Os intervalos das comparações com Roushar e McKee usam 10.000 reamostragens de posições completas, mantendo as previsões fixas. São condicionais aos modelos ajustados. Não refletem toda a incerteza de repetir o treinamento. A forte concordância dos ensaios nas mesmas trocas é distinta da capacidade de prever posições ausentes no treino. O próprio estudo de Manian já usou Roushar como referência, de modo que esta checagem retrospectiva precisa de validação prospectiva. [Tabela e erro absoluto médio](validacao.csv)

![Os intervalos das quatro comparações abrangem o zero.](intervalos.svg)

## Originalidade e próxima decisão

O agrupamento de classes funcionais da rodopsina foi descrito [em 1993](https://pubmed.ncbi.nlm.nih.gov/8253795/). O mapa de Manian identificou concentração espacial de intolerância na região intradiscal. Um [estudo sobre efeitos múltiplos de variantes de rodopsina](https://doi.org/10.1073/pnas.2624087123) também distingue abundância e sinalização. A comparação entre penalidade química, número de contatos e escolha do modelo nulo é uma reanálise exploratória. Não reivindicamos ineditismo. Para elevar H04, seria necessário testar estabilidade medida diretamente e função sustentada em posições e amostras independentes. Este conjunto só cobre RHO, portanto não comprova convergência entre genes para M03.

## Fontes e reprodução

- Manian e colaboradores, [Science Advances, 2026](https://pubmed.ncbi.nlm.nih.gov/42525778/), CC BY. [Repositório dos autores no commit utilizado](https://github.com/octantbio/rho-dms/tree/824c066e9130ae921c8d0bd80c34f12050a6cef8). Tabela suplementar 1, estimativas de estresse da figura 4 e dados de Roushar. Eliminamos registros repetidos de uma mesma troca na tabela de estresse.
- Roushar e colaboradores, [JBC, 2022](https://pubmed.ncbi.nlm.nih.gov/35850308/), CC BY. Conferimos no PDF da tabela S1 as intensidades basais das 119 trocas coincidentes. Das 123 linhas, três deleções e uma troca rotulada T160T ficaram fora.
- McKee e colaboradores, [JBC, 2021](https://pubmed.ncbi.nlm.nih.gov/34756884/), CC BY. Das 700 linhas da tabela S1, 660 alteraram o aminoácido. TM2 e TM7 aqui seguem os intervalos da tabela experimental, 74–97 e 287–309, diferentes dos limites topológicos usados nos demais testes.
- [UniProt P08100](https://www.uniprot.org/uniprotkb/P08100/entry) versão 250, sequência 1. [RCSB 5W0P](https://www.rcsb.org/structure/5W0P) e [AlphaFold DB](https://alphafold.ebi.ac.uk/entry/P08100) v6. [AAindex](https://www.genome.jp/aaindex/) GRAR740104, distância de Grantham, e KYTJ820101, hidropatia de Kyte e Doolittle.

Os [arquivos de entrada e hashes](fontes.tsv) ficam registrados no Git. O programa baixa os dados brutos para uma pasta irmã do repositório chamada `rhocache`. A reprodução integral usa NumPy e SciPy nas [versões do projeto](../../scripts/requirements.txt) e o comando `pdftotext` do Poppler. Para a checagem offline dos resultados resumidos basta o Python padrão. Execute da raiz do repositório, com as asserções ligadas.

```sh
OPENBLAS_NUM_THREADS=1 python3 padroes-matematicos/proteinas/rho.py
python3 padroes-matematicos/proteinas/grafico.py
python3 padroes-matematicos/proteinas/verificar.py
```

Semente 170401, acrescida de uma unidade para as permutações de 5W0P. O programa confere SHA-256, cobertura efetiva, identidades de aminoácidos e correspondência das tabelas. Se a fonte mudar a identificação ou o conteúdo, revise a série antes de atualizar o arquivo de hashes.
