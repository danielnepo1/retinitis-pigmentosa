# C · Glia de Müller, ciclo e reserva funcional

**Reanálise exploratória dos agregados da Fase 5.** A interação de ciclo na linhagem glial contrariou o incremento previsto no painel de RNA. A acuidade, medida em outro sistema, admite explicações concorrentes. Não há estimativa de regeneração nem de benefício visual em pessoas.

## Ficha científica do adaptador

O [protocolo 5E/5F](../fase5/PROTOCOLOS/GLIA_RNA.md) especifica as comparações, os marcadores, os pisos e o papel dos controles. O [protocolo anterior de RNA](../fase4/PROTOCOLOS/RNA.md) define os pools de PRPF31. Usamos os [agregados](../../resultados/fase5/glia/) com [fontes e direitos](../../manifests/fase5/glia_fontes.csv) e [procedência das entradas](../../manifests/fase5/glia_entradas.csv). O [relatório original](../fase5/GLIA_RNA.md) registra a preparação das matrizes, suas limitações e os estudos complementares. A análise é retrospectiva e os resultados de referência já eram conhecidos.

### 5E · O contraste de ciclo aumenta no contexto de lesão?

[Lee et al.](https://pubmed.ncbi.nlm.nih.gov/40133314/) estudaram camundongos. A fração por arquivo em pontos percentuais é 100 × perfis positivos / perfis retidos. Para ciclo, o painel exige detecção de pelo menos dois dos quatro genes Mki67, Top2a, Cdk1 e Pcna. A referência simples mantém a diferença entre braços observada sem lesão. O resíduo é a interação em pontos percentuais, dada por (exposto − controle) em d4 menos (exposto − controle) em d0. São cortes transversais. A hipótese primária prevê interação de ciclo positiva em SMART.

| Desenho e filtro | Ciclo, pp | Progenitor, pp | Ambos, pp |
|---|---:|---:|---:|
| SMART · principal | −0,354 | +4,037 | 0,000 |
| SMART · estrito | −1,379 | +6,942 | 0,000 |
| 10x · principal | +3,321 | −4,323 | +0,279 |
| 10x · estrito | +6,248 | −0,846 | +0,815 |

Em GSE290470, os dois arquivos controle d4 recebem o mesmo peso. Em separado, produzem −0,267 e −0,442 pp para ciclo no filtro principal. A baixa detecção restringe o resultado negativo ao painel e momento observados. Em GSE290239, a alteração genética e a seleção de glia putativa são diferentes. As direções opostas impedem tratar este segundo desenho como confirmação independente. Ambos pertencem ao mesmo estudo. Não é possível recuperar o número de animais independentes para construir intervalos por animal. A expressão de Prox1 não mede transferência da proteína.

### 5F · O sinal de RNA é uniforme?

Nos organoides [RPGR de Li et al.](https://doi.org/10.6084/m9.figshare.26240633.v5) e [PRPF31](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE307923), cada classe tem CPM = 10⁶ × contagem / biblioteca da classe. Exigimos pelo menos 20 células e 1 CPM em cada braço para reportar log₂[(CPM afetada + 1)/(CPM controle + 1)]. A referência de igualdade é zero. A comparação usa 12 pools distintos, um por condição e dia de cada estudo. Genes e anotações repetem pools. Dos 24 contrastes de CLRN1 e STAT3 em Müller, 21 foram elegíveis. Os demais mantêm os CPM observados e razão ausente.

Em RPGR, CLRN1 passa de +1,396 em D150 a −3,045 em D200 pela anotação publicada e de +0,698 a −1,639 pelo painel. Isso contraria uniformidade de direção. Em PRPF31, o painel dá −0,329 em D285. O controle D85 registra zero contagens, abaixo do piso. A pequena sobreposição das anotações, a confusão entre linhagem e condição e a maturação impedem uma interpretação causal. Dias entre estudos não são estágios equivalentes. Não inferimos diferenciação, fluxo energético, sobrevivência ou integração a partir destes contrastes.

### Identificabilidade da função

No painel 7i de Lee, o contraste de acuidade optomotora entre médias dos braços em rd10 foi +0,0068 em P25, +0,1223 em P35, +0,0398 em P45 e +0,0017 em P60, na escala da planilha. Cada diferença é o resíduo em relação ao controle. As idades ficam separadas. Faltam vínculos por animal entre linhas e tempos. Esses dados de degeneração genética não estão pareados às bibliotecas de lesão aguda.

**Diagnóstico algébrico posterior.** Suponha apenas para testar identificabilidade que o contraste positivo Δ seja a soma de duas contribuições desconhecidas, P de preservação e I de integração de células novas. Em cada idade, a matriz [1, 1] tem posto 1. Os extremos (Δ, 0) e (0, Δ) reproduzem a mesma observação com resíduo zero por construção, assim como todo o segmento entre eles. É um ajuste saturado sem teste externo. A aditividade não foi validada biologicamente. Nenhuma parcela é medida, e a acuidade por si só não distingue os mecanismos. Uma tarefa visual assistida também exigiria avaliação própria. Para discriminar os mecanismos são necessários dados vinculados de linhagem, sobrevivência, destino e atividade funcional na mesma unidade.

## Verificação computacional

Não há parâmetros fisiológicos ajustados. O adaptador recalcula a partir de numeradores e denominadores agregados e confronta interações, razões elegíveis e diferenças com a edição congelada, com tolerância absoluta de 10⁻¹⁰. Rejeita duplicações e controles incompatíveis. Os testes de reprodução não reclassificam células nem constituem validação biológica independente. A incerteza descritiva inclui filtros, controles d4 e anotações alternativas. Ausência de replicação independente impede inferência por doador ou animal.

```sh
python -m unittest discover -s tests/lab -p test_glia_lab.py -v
```
