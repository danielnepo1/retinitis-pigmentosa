# A • Rodopsina, tráfego e função

**Escopo exploratório.** A pergunta primária do [protocolo congelado](../fase4/PROTOCOLOS/RHO.md) é se incluir tráfego reduz o erro da previsão de Light em novas posições. O teste permanece **bloqueado** até obter o Dataset S02 final de Chen e conferir versão, referências, escalas, controles e filtros. Dark e abundância são secundários. Não há escores de Chen nesta execução.

## Evidência e observação

O [adaptador](../../retina_lab/adapters/rho.py) usa as extrações versionadas [Scott S2](../../manifests/fase5_ext/rho_s2.csv), [tese, cap. 5](../../manifests/fase5_ext/rho_colonias.csv) e [Manian](../../manifests/fase5_ext/rho_manian.csv). Consulte [fontes, controles e limitações](../fase5/continuidade/RHO.md) e [protocolo local](../fase5/continuidade/PROTOCOLOS/RHO_CLINICA.md). As leituras do repórter de levedura sob luz são normalizadas pelo WT. T representa tráfego composto basal em HEK293T, conferido por substituição na matriz da Fase 4 (P08100). A abundância total, a fração ativa e o acoplamento não são identificáveis separadamente por esse par de medidas. Os ensaios não quantificam visão.

O contraste descritivo entre tráfego médio de alelos RP e referência da Fase 3 foi 0,435 frente a 0,984. Na Fase 4 separar fundo e desvio elevou o MAE de superfície de 0,1081 para 0,1096 em log₁₀. Na [transferência da Fase 5](../fase5/PROTOCOLOS/RHO.md), adicionar a resposta a YC-001 elevou o MAE de 0,3998 para 0,4213 em log₂ de superfície +Ret/Apo. O IC nominal de 95% do ganho, de −0,0459 a 0,0020, inclui zero. Estes são resultados históricos lidos dos derivados, sem novos ajustes. A resposta por variante a OCT-980 segue bloqueada.

## Reprodução com Scott

Entre 34 trocas dirigidas, 23 têm T ≥ 0,70 e nove dessas têm sinal abaixo de 0,70. Há contraexemplos à concordância obrigatória nesse painel. Cinco persistem na [verificação posterior](../fase5/continuidade/PROTOCOLOS/SENSIBILIDADE_RHO.md) com T − 1,96 EP ≥ 0,70 e sinal mais semiamplitude do IC abaixo de 0,70. Essa verificação pressupõe aproximação normal para T e não corrige multiplicidade.

A previsão M0 é a média de treino. T usa regressão ridge univariada com intercepto livre. Com tráfego padronizado no treino, o coeficiente é Σ zᵢ(yᵢ − ȳ)/(1 + Σ zᵢ²). Recalculamos ambos retendo posições ou segmentos inteiros. B reúne topologia, química e identidade. M3 adiciona T a B. Reutilizamos as [previsões congeladas](../../resultados/fase5_ext/rho/predicoes.csv) desses dois modelos e conferimos M0 e T com tolerância absoluta 10⁻⁸. Calculamos resíduos observado menos previsto e MAE com o mesmo peso para cada posição.

| Recorte | Posições | MAE M0 | T | B | M3 |
|---|---:|---:|---:|---:|---:|
| Dirigido por posição | 33 | 0,488 | 0,307 | 0,499 | 0,428 |
| Dirigido por segmento | 33 | 0,503 | 0,304 | 0,547 | 0,517 |
| Transferência para colônias | 20 | 0,269 | 0,277 | 0,492 | 0,449 |
| Mesmo teste com fundo descontado | 20 | 0,288 | 0,327 | 0,521 | 0,496 |

No dirigido, T reduz o erro frente à média em 0,181, IC nominal de 95% [0,090, 0,265]. B − M3 tem direção positiva também por segmento, mas falha no requisito de limite inferior positivo por posição [−0,037, 0,174]. Os [intervalos arquivados](../../resultados/fase5_ext/rho/ganhos.csv) usam 10.000 reamostragens de posições, PCG64 4701, com previsões fixas. Não abrangem toda a incerteza do ajuste.

Na transferência, o treino usa só o dirigido. O teste exclui posições compartilhadas. O sinal de cada troca é a mediana por tabela dividida pela mediana de WT de plasmídeo, seguida da mediana entre tabelas. A sensibilidade subtrai o vetor vazio de ambos os termos antes da divisão. Os mesmos casos continuam uma só amostra. Misturas ficam excluídas. Falhas de controle, cobertura, unicidade ou divergências numéricas interrompem a execução. M3 errou mais que a média em ambas as escalas. A seleção, a plataforma compartilhada e as diferenças entre painéis impedem afirmar generalização externa.
