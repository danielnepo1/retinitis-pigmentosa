# Atlas mutacional da retinose pigmentar

**96 genes consultados, 73 com pelo menos uma variante no recorte estrito, 46 com trocas de aminoácido comparáveis e oito com pelo menos dez pares para testes espaciais.** A ausência de registros elegíveis pode refletir nomenclatura, tecnologia, cobertura ou regras de seleção. A lista segue o recorte de genes causais de ORPHA 791 do [catálogo do projeto](../mecanismos/genes.csv). A exclusão dos dois candidatos é específica desta análise.

[Consultar variantes de RP](rp.csv) · [Cobertura por gene](cobertura.csv) · [Comparadores](gnomad.csv) · [Padrões e testes](../padroes-matematicos/README.md)

## Da base pública aos pares

| Etapa | Quantidade | Unidade e critério |
|---|---:|---|
| ClinVar GRCh38 | 98.166 | Identificadores de variação com ao menos um símbolo da lista. |
| Atribuição unívoca por símbolo | 97.404 | Excluídas 762 entradas envolvendo mais de um gene. Inclui todos os fenótipos. |
| Patogênica ou provavelmente patogênica (P/LP) | 15.405 | Classificação agregada do ClinVar, ainda sem filtro por RP. |
| RP ampla | 4.086 | P/LP de origem germinativa e ao menos uma submissão P/LP contribuinte cujo fenótipo informado inclui a expressão “retinitis pigmentosa”. |
| RP estrita | 2.700 | Subconjunto com ao menos uma dessas submissões com critérios informados, revisão de especialistas ou diretriz, sem separadores de múltiplas condições no texto. |
| Substituição de uma base (SNV) | 1.620 | Também há 663 deleções, 224 duplicações, 93 microssatélites e 100 outras alterações no recorte estrito. |
| SNV com códon mapeado | 1.228 | 735 introduzem parada, 481 mudam o aminoácido, oito alteram o início e quatro são sinônimas. |
| Comparação principal | 480 | Das 481 variantes missense, uma de CLRN1 ficou sem referência elegível no pareamento. |

**O filtro é textual.** Uma variante pode ter outras indicações ou ter sido classificada com ajuda de dados funcionais e computacionais. O filtro pode perder diagnósticos descritos como síndrome de Usher, distrofia de bastonetes e cones ou por outra designação. Várias submissões para a mesma variante contam uma vez. Um ID de variação não identifica uma pessoa, uma família ou um evento mutacional independente. Duas alterações de DNA podem produzir a mesma substituição na proteína. Não há informação sobre cronologia de mutações na retina, segregação familiar, alelos em trans ou prevalência na população.

## O que há em cada arquivo

- [cobertura.csv](cobertura.csv) mostra o funil por gene, transcrito e grupo do atlas. No total geral, há 34.415 variantes benignas ou provavelmente benignas, 40.209 incertas e 5.777 com conflito. Outras classificações também existem.
- [variantes.csv](variantes.csv) retém 50.303 linhas para auditoria de P/LP, benignas ou provavelmente benignas e registros com submissão P/LP contribuinte que cita RP. A coluna `rp` usa categorias exclusivas. Para recuperar o grupo amplo, inclua também as linhas estritas. `scv_rp` contém os identificadores das submissões selecionadas. Os demais campos clínicos vêm da classificação agregada. O catálogo muda com o tempo.
- [rp.csv](rp.csv) acrescenta contagem de alelos alternativos e total avaliado em exomas gnomAD v4 com filtros aprovados e AC positivo, quando há coincidência exata de cromossomo, posição e alelos. Há 1.333 coincidências. **Campo vazio é dado indisponível.** Alelos com mais de dez bases são omitidos no CSV. `inicio` e `fim` vêm do ClinVar, `pos_vcf` segue a representação VCF. Use o link de cada registro para verificar detalhes.
- [gnomad.csv](gnomad.csv) registra o resultado das consultas dos 96 genes, hashes, disponibilidade de sequência idêntica no UniProt e totais para seis pareamentos. [pares.csv](../padroes-matematicos/dna/pares.csv) contém os próprios pares. O ID de referência usa a chave genômica no gnomAD ou o Variation ID no painel de benignas.

## Referências e limites

Usamos GRCh38 e [MANE Select](https://www.ncbi.nlm.nih.gov/refseq/MANE/) v1.5, com HGNC como chave. SAXO6 corresponde ao antigo MDM1. Para 91 transcritos codificantes, reconstruímos a sequência codificante a partir de RNA e éxons, verificamos os comprimentos e o códon de parada e conferimos a base de referência de cada SNV mapeada. Oito incompatibilidades na busca geral ficaram sem anotação de efeito. Em fita negativa, a troca é complementada na direção do transcrito. Posições de proteína, éxon e sequência codificante começam em 1. Cinco RNAs nucleares não recebem tradução artificial.

Usamos um transcrito por gene. A reconstrução não resolve isoformas específicas da retina, regiões repetitivas difíceis como ORF15 de RPGR, transcritos alternativos, efeitos de splicing ou a consequência das variantes estruturais. O arquivo mantém essas variantes quando elegíveis. O poder dos testes de substituições é particularmente limitado para genes dominados por deleções, duplicações ou mutações de parada.

Fontes públicas consultadas para esta edição de 24 de dezembro de 2026. [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) e MANE têm [arquivos e SHA-256](fontes.csv). [UniProt](https://www.uniprot.org/) tem [versões e SHA-256](uniprot.csv). Agradecemos ao [consórcio gnomAD e aos estudos participantes](https://gnomad.broadinstitute.org/about) pelos agregados disponibilizados. A seleção de controles e suas limitações estão no [método estatístico](../padroes-matematicos/README.md).

### CpG nas bordas

Usamos o [genoma hg38 da UCSC](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.2bit) para conferir todas as bases codificantes e recuperar os 2.702 contextos que incluem uma borda de sequência codificante ou éxon. Esses [trinucleotídeos](bordas.csv) seguem a orientação do gene e incluem a base genômica adjacente, mesmo quando é intrônica. A versão preliminar tratou contextos ausentes como ausência de CpG. A correção foi aplicada a todos os cálculos publicados. Os painéis alternativos que exigem 3, 5 ou 7 bases dentro de um mesmo éxon continuam excluindo as bordas incompatíveis. O arquivo twoBit de 30 de abril de 2015 tem SHA-256 `1f67aaa17a77b327738fe750ab37430a85dddf73c7d9189385ad1839259acec0`.

## Reprodução a partir das fontes

Execute a partir da raiz com Python 3.12. A cópia das fontes fica em uma pasta irmã chamada `fase3cache`, fora do Git. As tabelas do ClinVar são grandes. Se os arquivos nas URLs correntes mudarem, o programa interrompe a extração. Para repetir a edição exata, use arquivos com os hashes registrados. As APIs também podem mudar. Confira os hashes por gene antes de substituir um conjunto de resultados. Os testes principais rodam sem essas chamadas usando os pares congelados.

```sh
python3 atlas-mutacional/fontes.py
python3 atlas-mutacional/atlas.py
python3 atlas-mutacional/dominios.py
python3 atlas-mutacional/populacao.py
python3 atlas-mutacional/bordas.py
python3 atlas-mutacional/pares.py
```
