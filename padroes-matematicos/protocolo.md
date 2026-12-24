# Plano analítico da triagem de variantes

Registrado no Git após contar os casos e antes dos testes entre genes. Avaliamos diferenças entre anotações clínicas e trocas observadas. Não se estima a taxa de mutação nem a sequência temporal de aquisição de variantes.

## Comparação

Usar SNVs missense estritas do atlas. Descoberta em USH2A, RHO e EYS pela disponibilidade de casos e variedade de tamanhos. Testar a direção nos demais genes. Essa separação admite laboratórios em comum. A análise agrupada é exploratória. Os dados de tráfego em RHO formam outra linha funcional.

Parear sem reposição cada caso e uma missense rara do gnomAD v4 por gene, mudança de base orientada no transcrito e presença de CpG. Exomas PASS, contagem positiva, pelo menos 100 mil alelos avaliados e frequência menor que 0,01%. Excluir variantes patogênicas e provavelmente patogênicas do catálogo. Reavaliar com controles benignos do ClinVar e contextos exatos de 3, 5 e 7 bases em um único éxon. Incluir sensibilidade ao aminoácido original e à posição no códon.

## Testes

- Em genes com pelo menos dez pares, comparar concentração em janelas de 5%, 10% e 20% da proteína, distância média logarítmica entre posições sucessivas e maior pico espectral em períodos inteiros de 2 a 40 resíduos. Repetir a varredura em cada permutação. Referências secundárias com posições uniformes e posições elegíveis dentro do transcrito.
- **M01.** Comparar extremos dos domínios, repetições e hélices transmembrana anotados no UniProt. Primeiro e último quinto da região em pares com ambos os membros anotados e sequência idêntica à referência.
- **M02.** Comparar o uso relativo de códons na janela de 30 a 50 códons adiante da posição mutada e na janela espelho anterior. A hipótese prevê enriquecimento relativo de códons pouco usados adiante. Medir também mudança local de uso. Não há medida direta de tempo ribossomal.
- **M03.** Testar distância de Grantham, mudança de classe de carga, hidrofobicidade e perda ou ganho de cisteína. Examinar proximidade de junções de éxons e contexto separadamente. Descrever matriz de substituições, motivos, entropia, classes e posição no códon.
- **M04 e M05.** Em análise paralela, verificar identificabilidade de um limiar metabólico e capacidade preditiva das redes com os dados disponíveis.

Cada contraste primário pareado terá 100 mil permutações de rótulo. Usar p empírico com correção de uma unidade e ajuste Benjamini–Hochberg a 5% nos testes principais de sequência. Exigir ao menos 20 pares para inferências agrupadas. Documentar perdas. Divergência de direção, insuficiência amostral, vieses e dependência do comparador pesam contra a generalidade. Uma diferença reproduzida internamente ainda exige amostra clínica independente e busca de anterioridade.
