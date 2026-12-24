# Revisão adversarial N4 da extensão

**Parecer de 24/12/2026 UTC.** Os resultados conferidos sustentam as conclusões descritivas, com ressalvas de seleção e influência. O ganho de acrescentar tráfego ao modelo de contexto permanece inconclusivo. A média dos erros de previsão de Arr3 muda de interpretação com a retirada de um braço. Em um subclone, a direção de CLRN1 depende conjuntamente da classificação glial e da presença de um organoide.

Outro agente computacional revisou as mudanças de `84d64f3` até `17c6deb` nesta linha de trabalho. A [contraprova](../../../scripts/fase5_ext/revisor.py) usa uma implementação separada, os mesmos depósitos e parte dos mesmos dados derivados. Houve acesso aos resultados antes da revisão. A independência se limita à implementação e à leitura crítica. Permanecem pendentes avaliação humana externa e replicação em dados independentes. A revisão não cobre a síntese posterior, o painel ou a integridade de cada citação.

## RHO · como poderia surgir uma falsa evidência de previsão?

**Transcrição ou mistura de escalas.** Conferi visualmente as 41 entradas do [manifesto das colônias](../../../manifests/fase5_ext/rho_colonias.csv) com as quatro páginas renderizadas da tese de Scott, PDF 236–239, S5.2–S5.5. Conferem 12 controles explícitos, duas entradas excluídas por mistura possível ou indicada e 27 sinais usáveis. Os controles de vetor são as linhas identificadas como *Empty*, excluindo colônias da seleção anotadas como vetor vazio. Admiti somente os controles WT de plasmídeo. A mediana das quatro leituras G188E é 5,6975. Sua razão passa de 0,739 a 0,669 ao descontar o vetor. M216T aparece em duas tabelas. Contar essas leituras como trocas independentes inflaria a cobertura.

Reabri a planilha S2 de Genetics e conferi posição, troca, escuro, luz, ativação e intervalo das 34 missense. A coluna G corresponde ao sinal sob luz normalizado. Em L125R a média bruta sob luz é menor que no escuro, embora G seja positiva. Usar G como ganho sobre o escuro mudaria o significado do ensaio. Também conferi tráfego, erro padrão e diferença com YC-001 nas 57 entradas de Manian. Os quadrantes e as cinco discordâncias que persistem além das margens conferem. As margens são diagnósticas, sem cobertura simultânea garantida.

**Vazamento e comparação fraca.** Recriei os segmentos, codificações de identidade, partições e ajustes ridge pela forma dual, usando somente o treino para padronizar. Reutilizei as três variáveis químicas da matriz da Fase 4. Retive as duas trocas da posição 164 juntas. Recalculei as [800 previsões](../../../resultados/fase5_ext/rho/predicoes.csv), 32 linhas de desempenho e 32 contrastes com 10 mil reamostragens pareadas. Repeti os 2 mil reajustes do painel dirigido usando pesos de multiplicidade. Não encontrei divergência acima da tolerância absoluta de 5,1 × 10⁻⁹. As correlações fortemente negativas de M0 têm explicação aritmética. Com uma troca por posição, a média das demais cai quando o valor omitido sobe.

| MAE por posição | Média | Mediana do treino, diagnóstico posterior | T | B | M3 |
|---|---:|---:|---:|---:|---:|
| Dirigido | 0,488 | 0,469 | 0,307 | 0,499 | 0,428 |
| Colônias | 0,266 | 0,272 | 0,281 | 0,399 | 0,421 |
| Dirigido → colônias | 0,269 | 0,386 | 0,277 | 0,492 | 0,449 |
| Mesma transferência descontando o vetor | 0,288 | 0,375 | 0,327 | 0,521 | 0,496 |

A mediana das respostas de treino fornece uma referência simples para perda absoluta. T supera ambas as constantes no dirigido. Na transferência, vence a mediana, perde para a média e o ganho frente à média admite ambos os sinais. B−M3 também admite ambos os sinais. As posições 15, 164 e 299 ficaram fora do teste de transferência. **Só G188E entre as 20 trocas de teste tem T <0,70**, contra 11 de 34 no treino. Há pouca informação sobre transporte de respostas com tráfego baixo. A seleção, o fundo, o laboratório comum e os denominadores compartilhados limitam a interpretação dos intervalos por posição. Medir T da própria troca é requisito do modelo. [Scott](RHO.md) não resolve a questão primária de Chen.

## Outros eixos · o que resiste a objeções?

- **[Energia](ENERGIA.md).** Reabri as duas planilhas de P4. O ganho proporcional de NAD+ na previsão de ATP é +0,132, intervalo de −0,301 a +0,450, e passa a −0,044 na escala relativa publicada. Recalculei também o contraste Arr3 com os agregados. Nos quatro braços, o ganho de prever Arr3 por ATP frente a 1 é −0,038. Omitindo cada braço por vez, vai de −0,118 a +0,050, com inversão ao retirar FCCP. Essa sensibilidade posterior restringe a conclusão ao painel observado. O controle comum e a falta de vínculo individual entre histologia e RMN impedem tratar os erros como quatro replicações independentes. Não reimplementei a dinâmica M0–M4.
- **[RNA](RNA.md).** Recalculei classificação glial, denominadores e CLRN1 dos 21 organoides desde as matrizes de RNA, inclusive atribuição por etiquetas em USH2A. Os oito contrastes principais e estritos e suas omissões conferem. Ao combinar, após os resultados, a seleção SOX9/VIM e a omissão de uma unidade por vez, G8 varia de **−0,326 a +0,347** em log₂, embora a estimativa completa seja +0,106. B7, E11 e USH1C permanecem positivos nesse diagnóstico. Isso enfraquece a estabilidade de G8 e mantém a objeção à queda uniforme. O mesmo controle parental serve a três comparações. As duas linhagens de USH1C confundem condição e linhagem. Conferi os 42 contrastes de estados a partir de contagens por arquivo. Não reanalisei as matrizes de ASCL1 e YAP nem a subamostragem por profundidade. Arquivos de retinas agrupadas não identificam variação entre animais.
- **[Lisossomos](LISOSSOMOS.md).** Reabri as oito matrizes de RNA do EPR e confirmei os 48 contrastes pareados. Para IDUA, 2/4 doadores com detecção nas duas regiões e inversão ao mudar o mínimo de núcleos deixam o viés regional indeterminado. Os 1.707 núcleos não aumentam o número de pares. O RNA em tecido saudável não localiza a origem da lesão em deficiência de IDUA.
- **[Clínica](CLINICA.md).** O comunicado do patrocinador confirma 4/8 com mudanças favoráveis nas tarefas. Usando a margem de 6/10 no corte retrospectivo de FST, enumerei tabelas inteiras compatíveis com cada total possível de 4 a 6 respostas em tarefas. Todos admitem associação positiva e negativa. Conferi também trechos dos protocolos e planos de Hirami, incluindo a correção de sentido do FST na emenda 2.2 → 2.3, o limite ambíguo de exatamente 3 dB e a avaliação descritiva de duas pessoas. A anatomia às 52 semanas não localiza o sinal funcional. Sem readjudicação de pacientes ou acesso ao apêndice integral do PIONEER.

## Cronologia e reprodução

Os protocolos de [RHO e clínica](PROTOCOLOS/RHO_CLINICA.md), [energia](PROTOCOLOS/ENERGIA.md), [RNA](PROTOCOLOS/RNA.md) e [EPR](PROTOCOLOS/LISOSSOMOS.md) antecedem as respectivas tabelas no histórico Git. A [emenda de escala](PROTOCOLOS/RHO_ESCALAS.md) veio após inspeção parcial. O [plano de sensibilidade de RHO](PROTOCOLOS/SENSIBILIDADE_RHO.md) já cita os resultados, embora seu commit preceda o dos CSV. Os diagnósticos de RNA, da escala relativa de P4 e de Arr3 também são posteriores à inspeção. A ordem dos commits documenta a sequência de versões e não comprova cegamento.

Na raiz, executar com o ambiente da Fase 5. A primeira chamada usa apenas arquivos versionados. A segunda acrescenta os arquivos locais em `../rhocache` e `../scratch/{rho,energia,liso,rna_ext}`, os reajustes de RHO e as matrizes de organoides. Para estas, reservar 6 GB de RAM. Nenhuma chamada baixa arquivos ou sobrescreve resultados. [Saída da execução completa](../../../manifests/fase5_ext/revisor.txt).

```sh
export OPENBLAS_NUM_THREADS=1
../rp5-env/bin/python scripts/fase5_ext/revisor.py
../rp5-env/bin/python scripts/fase5_ext/revisor.py --fontes --rna
```
