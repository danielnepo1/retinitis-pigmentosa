# Do gene ao desfecho

O [atlas inicial](../dados/atlas.csv) reúne 98 entradas da Orphanet para ORPHA 791, incluindo dois candidatos. Os [13 grupos](../docs/mecanismos.md) distinguem fototransdução, ciclo visual, transporte ciliar, processamento de RNA, metabolismo e outras funções. O [catálogo ampliado](genes.csv) resolve os 98 símbolos e acrescenta 86 [genes de contexto](genes_adicionais.txt), totalizando 184. A classificação “Complementar” pode incluir marcadores celulares, comparadores de outras doenças, componentes de vias e alvos experimentais.

| Ponto da cadeia | Exemplo | Medida que discrimina explicações |
|---|---|---|
| Defeito primário | RPE65 e reciclagem do cromóforo | Mobilidade com pouca luz e sensibilidade em olhos com retina viável |
| Segmento externo | RHO e estabilidade, RPGR e transporte ciliar | Função durável além da localização da proteína |
| Excitabilidade | PDE6B, GMP cíclico, canal CNG e PARP | Velocidade de perda em fenótipos com atividade de canal distinta |
| Processamento de RNA | PRPF31, USH2A e pequenos RNAs nucleares | Transcrito, proteína funcional e efeito visual por variante |
| Suporte do tecido | MERTK no epitélio, CLRN1 na glia de Müller | Fagocitose e integridade glial em paralelo à função dos fotorreceptores |
| Perda secundária | NXNL1, disponibilidade de substratos, NAD e SARM1 | Função central longitudinal condicionada à reserva inicial |
| Circuito remanescente | Ruído associado ao ácido retinoico | Localização, resolução temporal e navegação em condições comparáveis |

As fontes de cada conexão estão nas [perguntas](../hipoteses/README.md) e nas [comparações](../outras-doencas/README.md). A sequência varia conforme o subtipo. Sintomas parecidos podem ter causas celulares distintas.

**Leitura das colunas.** Símbolos, aliases e identificadores Ensembl foram mapeados pelo [HGNC](https://www.genenames.org/). Os campos ClinVar vêm do [resumo por gene](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/gene_specific_summary.txt) datado de 20/12/2026. Contam alelos totais, alelos relatados como patogênicos ou provavelmente patogênicos e alelos com conflitos **em todas as condições**. Valores ausentes foram deixados em branco. Essas contagens não medem prevalência, penetrância, força de evidência de RP ou elegibilidade pessoal.
