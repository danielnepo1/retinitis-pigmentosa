# Quantos grupos independentes planejar?

O [utilitário](../../retina_matrix/power.py) estima por simulação a probabilidade de o limite inferior do intervalo de confiança de 95% do ganho em erro absoluto médio (MAE) superar uma margem prévia. **A pergunta cobre somente o critério de ganho.** Os outros critérios da [validação](VALIDACAO.md), como erro absoluto máximo aceitável, largura, cobertura e abstenção, podem exigir amostras maiores.

## Preparar o piloto

Use previsões fora do ajuste em dados de desenvolvimento, sem consultar a reserva de confirmação. Compare candidato e referência exatamente nas mesmas observações elegíveis. Calcule o MAE de cada método dentro de cada grupo. A coluna `group` deve identificar uma unidade independente por linha, usando códigos opacos. Se a unidade é a pessoa, mantenha os olhos e visitas dessa pessoa no mesmo grupo. Se a dependência relevante estiver no lote, reveja a unidade de planejamento e o protocolo de avaliação.

O CSV em UTF-8 usa ponto decimal, vírgula como separador e o cabeçalho exato do exemplo. Em `partition`, use `pilot` para o piloto de desenvolvimento ou `synthetic` para um exercício artificial. Não inclua informações pessoais. O leitor recusa partições de teste, grupos duplicados, unidades diferentes, valores inválidos, menos de dois grupos e dispersão nula das diferenças. Cabe ao custodiante verificar a origem e a independência de fato.

## Exemplo sintético reproduzível

Na raiz do projeto, execute em Bash com as dependências da Matrix instaladas. Os seis grupos e os valores em pixels são inventados. A margem de 0,05 px e o efeito de 0,12 px servem apenas ao exemplo.

~~~bash
PILOTO=$(mktemp)
cat > "$PILOTO" <<'CSV'
partition,unit,group,reference_mae,candidate_mae
synthetic,px,demo-0,1,1.1
synthetic,px,demo-1,1,0.8
synthetic,px,demo-2,1,0.8
synthetic,px,demo-3,1,1
synthetic,px,demo-4,1,0.9
synthetic,px,demo-5,1,1.15
CSV
python -m retina_matrix.power "$PILOTO" --effect 0.12 --margin 0.05 \
  --sizes 12 24 48 96 --target 0.80 --simulations 2000 --seed 3049
python -m unittest discover -s tests/matrix -p test_power.py -v
~~~

| Grupos avaliáveis | Potência simulada | IC simultâneo de Monte Carlo | Passagem quando o ganho real é igual à margem |
|---:|---:|---:|---:|
| 12 | 37,95% | 34,99% a 40,97% | 3,50% |
| 24 | 63,20% | 60,19% a 66,14% | 3,70% |
| 48 | 90,10% | 88,14% a 91,84% | 2,90% |
| 96 | 99,60% | 99,04% a 99,89% | 2,45% |

No exemplo, `first_power_size` é **48** porque esse é o primeiro tamanho da grade cujo limite inferior de potência alcança 80%. O campo fica `null` se nenhum tamanho satisfaz a meta. Ele não identifica o mínimo entre valores ausentes da grade e ignora outros critérios de liberação. Para 24 grupos, o limite inferior da taxa de passagem na margem supera 2,5%, um alerta de possível excesso de falsos positivos.

## Como a simulação funciona

1. Para cada grupo, calcule a diferença pareada `d = reference_mae − candidate_mae`. Ganho positivo favorece o candidato. Cada grupo recebe o mesmo peso. O programa informa média e desvio padrão amostral das diferenças do piloto.
2. Com `m` grupos no piloto, forme os resíduos `(d − média) × √(m / (m − 1))`. O fator reproduz, na distribuição empírica reamostrada, a variância amostral do piloto. O efeito esperado é uma hipótese explícita independente da média observada. Justifique-o com evidência anterior e escolha uma margem não negativa baseada na repetibilidade e relevância científica. Exige-se efeito maior que a margem, ambos na unidade do MAE.
3. Para cada tamanho `n`, simule estudos por sorteio com reposição de `n` resíduos. A semente externa combina `--seed` e `n`. Adicione o efeito esperado em um cenário e a própria margem no cenário de controle. Os dois cenários usam os mesmos sorteios.
4. Em cada estudo, use 2.000 reamostragens pareadas por grupo, com semente fixa 3001, como no avaliador. O algoritmo usa contagens de sorteios para calcular as médias. Somar uma constante desloca o percentil pelo mesmo valor. A aprovação do critério exige que o percentil 2,5% do ganho médio seja **estritamente maior** que a margem.
5. A fração de estudos que passam estima a potência em `power` e a taxa de passagem no limite nulo em `at_margin`. Para as duas taxas de todos os tamanhos, `mc_ci95` usa intervalos binomiais exatos de Clopper–Pearson com ajuste de Bonferroni. Para `k` tamanhos, cada cauda recebe `0,05 / (4k)`. A cobertura simultânea de Monte Carlo é de pelo menos 95% para a grade fixada.
6. O campo `excess_at_margin` sinaliza quando o limite inferior da taxa na margem excede os 2,5% nominais da cauda superior. Examine esse alerta antes de escolher o tamanho. A ausência do alerta não comprova controle de erro em dados reais.

## Uso e limites

- Informe em `--sizes` uma grade de 2 a 5.000 grupos avaliáveis por estudo. O teto limita a memória da matriz de reamostragem. Os valores padrão são 2.000 estudos por tamanho, semente 3049 e meta 0,80. Aumente `--simulations` para reduzir o erro numérico, sobretudo perto da meta.
- A saída JSON registra o SHA-256 do CSV, parâmetros e estatísticas agregadas. Preserve o piloto e as justificativas em local privado. O utilitário não consulta o banco de reservas, não treina modelos e não publica resultados.
- O intervalo de Monte Carlo descreve a precisão da simulação condicionada ao piloto. Um piloto pequeno pode omitir caudas ou subgrupos críticos. O método pressupõe independência, dispersão transportável e uma mudança de localização das diferenças. Não simula mudança de aparelho, reajuste do candidato, perdas, censura ou correlação entre unidades.
- Planeje cenários plausíveis de efeito e variabilidade antes do estudo. Dimensione também as perdas esperadas, o treino e a calibração separadamente. Replicações da mesma unidade e simulações adicionais não criam novas pessoas ou animais.
