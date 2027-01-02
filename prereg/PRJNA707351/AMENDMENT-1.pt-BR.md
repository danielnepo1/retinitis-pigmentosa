# Emenda 1 · Pré-registro PRJNA707351 (conferência estrutural cega)

- **Escrita em:** `29/12/2026 23:02 BRT (UTC-3)`
- **Emenda o protocolo** travado no commit `2c41bdbe7f0883729691d175d7d2ce1492f38d90` (PR draft #17).
- **Quando:** depois da conferência estrutural dos objetos e **antes** de qualquer leitura de resultado. Os dois arquivos originais não foram alterados. Esta emenda só acrescenta regras.

## O que foi lido
Só o relatório estrutural da conferência. Nenhum arquivo `.Robj` foi aberto e nenhuma expressão de gene foi calculada. O relatório não traz expressão de `Gnat2`, `Gnat1`, `Cnga1`, `Cnga3`, `Pde6a`, `Pde6c` nem de opsinas, e não compara expressão por genótipo. As tabelas por animal são só número de células e QC técnico.

## Os 5 achados
1. Há contagens brutas inteiras. Os objetos estão no nível do animal, com 8 rótulos: `Het_1`, `Het_3`, `Het_4`, `Het_5` e `WT_1` a `WT_4`. As 2 bibliotecas de cada animal não estão separadas. Confirmado. Detalhe: em `Seurat.Robj` o rótulo do animal está no sufixo do barcode, porque a coluna de amostra só existe no objeto final.
2. Os objetos têm `Het_5`; o registro público tem `Het_2`. Confirmado. Se são o mesmo animal ainda não está verificado.
3. `MCA_annotation(2)` e as versões suavizadas trocam rótulos de fotorreceptores em relação a `comb_cluster` e `MCA_annotation(1)`. Confirmado.
4. 189 células saíram entre 8.827 e 8.638, todas do cluster 12. Confirmado, com um detalhe: o cluster 12 vai de 190 para 1, não para zero.
5. `percent.mito` está guardado como fração de 0 a 1. Confirmado.

## Regras travadas
- **Unidade:** soma das contagens brutas por rótulo de animal. Não há como somar as 2 bibliotecas, então o efeito de biblioteca não pode ser medido e fica como limitação. Rótulo ausente, duplicado ou fora dos 8 → `BLOCKED`.
- **`Het_5`:** a análise principal usa os 4 Het, com `Het_5` marcado como rótulo não verificado. É obrigatório repetir sem `Het_5` (3 contra 4), com 35 permutações. O menor p bilateral possível é `2/35 ≈ 0,057`. `CONSISTENT` ou `INCONSISTENT` exige a mesma direção nessa repetição; se divergir, `INDETERMINATE`. Nessa repetição, a regra de concordância passa a ser `3/3`. Se os autores disserem que `Het_5` não é `Het_2`, ou que não pertence à coorte, a análise sem `Het_5` vira a principal, qualquer que seja o resultado. Se confirmarem que é o mesmo animal, sai a marca de não verificado. Sem resposta, vale a principal com a marca. A regra vale antes e depois de olhar o resultado.
- **Anotação:** a classificação principal continua sendo o voto cego com marcadores que não são os genes-alvo. A anotação dos autores passa a ser `comb_cluster`, e `MCA_annotation(1)` precisa concordar. Célula em que as duas discordam sobre cone ou bastonete sai dessa variante. `MCA_annotation(2)` e as versões suavizadas não entram em nenhum critério.
- **Objeto principal:** `Seurat.Robj` (8.827 células). `seurat_mat_final.Robj` (8.638) é sensibilidade obrigatória. Se a direção divergir entre os dois, `INDETERMINATE`.
- **Mitocôndria:** a fração é recalculada a partir das contagens brutas dos genes `mt-`. O `percent.mito` guardado não é usado. Limiares: QC padrão `≤ 0,10`; sensibilidade de profundidade `≤ 0,10`; QC estrito `≤ 0,05`. O protocolo não tem limiar de 20%.

## O que não muda
Hipóteses, margem de `0,10`, pisos de 20 e 50 células, veto, e todas as proibições. A emenda não afrouxa nenhum critério. Continua valendo: menos de 3 animais válidos num braço → `INDETERMINATE`. Classe `F2`, não é `G6`, e `G4`/`G6` seguem `BLOCKED`.
