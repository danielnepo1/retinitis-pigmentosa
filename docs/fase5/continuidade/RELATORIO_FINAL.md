# Fase 5 · O que as novas medidas funcionais mudam na investigação da RP

**Continuidade de 24 de dezembro de 2026** · [Resumo executivo em PDF](../../../relatorios/Fase5-continuidade.pdf) · [Painel offline](../../../Painel-fase5.html) · [Tabelas e figuras](../../../resultados/fase5_ext/) · [Reproduzir](REPRODUZIR.md) · [Avaliação crítica](PARECER.md)

**Prioridade científica.** Obter o Dataset S02 de Chen com o dicionário e executar o teste de sinalização sob luz em posições de RHO reservadas. Há agora uma razão experimental mais forte para essa escolha. Das 23 substituições com escore de tráfego de pelo menos 0,70 em células humanas, **nove ficaram abaixo de 0,70 no ensaio de luz em levedura**. Cinco continuaram discordantes ao considerar as margens de erro publicadas. Um modelo ampliado teve erro maior que a média simples ao passar para outro painel.

Essa discordância pode resultar da biologia do pigmento, da medição ou do sistema celular. A164V ilustra o problema. A variante apresenta tráfego de 0,976 e sinal de 0,01 em levedura, mas o estudo recuperou pigmento funcional em sistema mamífero. O próximo teste precisa distinguir quantidade de receptor, atividade basal e sinal sob luz antes de inferir a função do bastonete. O corte de 0,70 é descritivo. **Não há demonstração de cura, eficácia clínica de uma intervenção ou recuperação completa da visão.**

[70 itens e seus estados](ESTADO_FINAL.csv) · [267 registros de fontes](FONTES.csv) · [Protocolos](PROTOCOLOS/) · [Resultados negativos](RESULTADOS_NEGATIVOS.md) · [Nove bloqueios e decisões de compra](PENDENCIAS_ACESSO.md) · [Histórico e revisão](REVISAO.md)

## 1. O que se resolveu desde a Fase 4

A base mais avançada já era a [primeira edição da Fase 5](../RELATORIO_FINAL.md), no [PR 2](https://github.com/danielnepo1/retinose-pigmentar/pull/2), SHA `84d64f32c2544dd3ed70c8649af5b987bbb103fe`. Ela descende integralmente da [Fase 4](../../fase4/RELATORIO_FINAL.md). A extensão foi aberta em `fase5/continuidade-mecanismos`. A [verificação de ancestralidade](REVISAO.md) distingue o que já existia dos estudos feitos nesta continuidade. Permanecem 96 genes históricos, 73 no recorte estrito e 480 pares principais. IDUA fica em extensão curada, fora desses denominadores.

| Eixo | Já disponível na base verificada | Trabalho adicional desta edição |
|---|---|---|
| [5B · RHO](RHO.md) | Comparação de superfície e um caso mapeado de cinética de transducina. | Recuperamos a S2 pública de Scott, conferimos 34 missense em 33 posições contra a tese e extraímos outro painel de 23 trocas. Cruzamos com Manian e os ensaios compatíveis. Produzimos 800 previsões com controles e sensibilidades. |
| [5C · Metabolismo](ENERGIA.md) | [Inventário Dryad](../../../manifests/fase5/metab_dryad.csv) de 14 arquivos e testes de Wögenstein, Feng e TXNIP/LDHB por domínio. | Medimos razões para glicose, lactato, NAD+, NADH, ATP e ADP nas mesmas amostras de retina murina em P4. Testamos as cinco formulações históricas e comparadores em novos dados. Verificamos ainda quatro condições de explante com controle comum. |
| [5D · IDUA](LISOSSOMOS.md) | [Submatriz alélica e dois atlas](../IDUA.md), 12 variantes da série de Lin e dois comparadores. | Processamos oito matrizes do epitélio pigmentar da retina (EPR), 1.707 núcleos de quatro doadores saudáveis. Confrontamos a distribuição regional com a patologia canina e com CLN3 e PPT1. |
| [5E · Glia](RNA.md) | [Nove matrizes de Lee e acuidade](../GLIA_RNA.md), diferenças por modelo e estágio, comparação com peixe-zebra e outros mamíferos. | Reanalisamos dois sistemas humanos de ASCL1 e glia murina rastreada sob YAP. Quantificamos coexpressão, dependência da captura e influência de cada arquivo. |
| [5F · Replicação](RNA.md) | O acesso a RPGR foi resolvido na primeira edição, com piloto e 65.101 células de oito bibliotecas, duas linhagens não isogênicas. PRPF31 e a [deduplicação das 20 colunas RDH12](../../../resultados/fase4/rna/rdh12_duplicatas.csv) já estavam integrados. | Reanalisamos duas séries distintas, 14 organoides USH2A e sete USH1C. Comparamos somas de contagens por organoide e classe, composição e robustez à classificação. |
| [5G · RUSH2A](CLINICA.md) | Protocolo de predição e contrato sintético, minuta com campos mínimos. | Confirmamos que os hashes de formulário e governança não mudaram. [Minuta pronta para revisão do responsável](../MINUTA_RUSH2A.md). Não houve uso de dados individuais. |
| [5H · Recuperação](CLINICA.md) | [Matriz de 11 domínios](../../../resultados/fase5/clinica/matriz.csv) para regeneração, transplante e optogenética. | Recuperamos os cinco documentos de Hirami e identificamos mudanças nos critérios. Calculamos os limites de concordância entre sensibilidade luminosa e tarefas no PIONEER. |

O inventário mantém 53 itens e acrescenta 17. Os totais são 13 concluídos, nove parcialmente concluídos, 12 refutados no escopo testado, 17 inconclusivos, nove bloqueados por dados e dez sem teste. O denominador inclui tarefas técnicas e hipóteses relacionadas. Não representa uma taxa de sucesso.

## 2. Entradas mínimas ainda necessárias

- **RHO.** Falta o [S02 final de Chen](https://doi.org/10.1073/pnas.2624087123) com referência, escalas e exclusões. A [S2 de Scott de 2019](https://doi.org/10.25386/genetics.7414109.v1) é um ensaio complementar. A biblioteca maior de Scott 2024 também carece de tabela e controles. Para OCT-980, falta a matriz quantitativa com veículo, unidades, dispersão e filtros para as 6.612 trocas anunciadas. A designação órfã e o Fast Track não fornecem essa matriz. O [NCT07408232](https://clinicaltrials.gov/study/NCT07408232) tem segurança e tolerabilidade como objetivo primário.
- **Células e tecidos.** Para H01 faltam uso de substratos, redox, energia e função na mesma unidade de cone. Para Arg100Gly, RNA alélico retiniano, controles e atividade enzimática no tecido correspondente. Para generalizar o RNA, faltam linhagens e diferenciações independentes em estágios comparáveis.
- **Clínica.** Para RUSH2A, elegibilidade confirmada pelo JAEB, signatário, avaliação ética aplicável, contrato e dicionário com vínculo participante–olho–visita, perimetria basal e área EZ basal e aos 48 meses. Para PIONEER, protocolo e apêndice para auditar duração e perdas, além de tabulação conjunta protegida por visita, tarefa e condição do dispositivo.

O [registro detalhado](PENDENCIAS_ACESSO.md) identifica onde obter cada entrada, condições, materiais alternativos e a ação seguinte. Nenhum pedido foi enviado, nenhum termo foi assinado e nenhuma aprovação ética foi presumida.

## 3. O que as fontes adicionais sustentam

### Preservar função existente

![Tráfego e sinalização de RHO com comparação dos modelos](../../../resultados/fase5_ext/rho/funcao.png)

**RHO.** [Scott](https://pubmed.ncbi.nlm.nih.gov/30514708/) e [Manian](https://pubmed.ncbi.nlm.nih.gov/42525778/) fornecem medições experimentais distintas. A correlação de Spearman foi 0,677 no painel dirigido. T4K, M39R, L125R, A164V e V345M permaneceram abaixo do corte de sinal com tráfego acima dele ao considerar as margens. M39R é limítrofe. Em L125R, a média bruta no escuro é 3,49 e sob luz é 3,14. A atividade normalizada publicada de 0,42 incorpora o nível basal. Não se pode interpretá-la como amplitude evocada.

Ao deixar uma posição de fora por vez, o modelo de tráfego isolado (T) reduziu o erro absoluto médio (MAE) de 0,488 para 0,307 frente à média do treino. No contraste de interesse, o modelo de identidade, posição e química B teve MAE 0,499 e B acrescido de T, chamado M3, teve 0,428. Ganho +0,071 com intervalo nominal de 95% de −0,037 a +0,174. O intervalo com reajuste foi de −0,094 a +0,258. **O ganho incremental não ficou estabelecido.**

Em 20 posições disjuntas de outro painel, o MAE foi 0,449 para M3, 0,277 para T e 0,269 para a média simples. Só G188E tinha T abaixo do corte nesse teste. A tese e a S2 dirigida repetem as mesmas medidas, e os dois painéis de Scott compartilham laboratório. Há separação por posição, sem replicação independente de laboratório. As respostas a YC-001, 9-cis-retinal e OCT-980 permanecem distintas. [P23H com metformina](https://pubmed.ncbi.nlm.nih.gov/28065882/) mostra por que melhora de tráfego não basta para concluir neuroproteção.

![Razões de energia e marcador de cones em experimentos distintos](../../../resultados/fase5_ext/energia/transferencia.png)

**Energia.** A nova [série Nmnat1](https://pubmed.ncbi.nlm.nih.gov/34878972/) fornece um teste fora de Feng, que passou a ser usado só para calibração. Em P4, seis amostras por braço, as razões de picos KO/controle foram 1,330 para glicose, 0,594 para lactato e 0,707 para ATP. A relação proporcional NAD+–ATP teve ganho de +0,132 sobre a razão constante 1, intervalo de −0,301 a +0,450. Na escala relativa dos autores, o ganho passou a −0,044. Lactato isolado e mínimo dos substratos coincidiram. As cinco simulações não distinguem a necessidade de ambos os substratos nesse braço.

Em [explantes WT](https://pubmed.ncbi.nlm.nih.gov/38739438/), a condição 1,9-DDF apresentou 113,7% do ATP e 8,9% da densidade de cones Arr3+ do controle. São médias de experimentos por condição, sem correspondência individual. A ordem dos erros médios para prever Arr3 mudou ao omitir FCCP. O achado reforça a necessidade de medir cada classe celular. Não quantifica fluxo, morte de cones ou visão.

**IDUA.** A [série de Lin](https://pubmed.ncbi.nlm.nih.gov/42838055/) compreende 14 pessoas de 12 famílias. Sete das nove examinadas sistemicamente em profundidade não exibiam manifestações de MPS I na última avaliação. Para Arg100Gly, atividade específica de 133,36% da referência na construção codificante e cerca de 1,3% de leituras canônicas no ensaio alélico de sangue medem etapas distintas. Não há limiar diagnóstico inferível. No EPR saudável, apenas 2/4 doadores tiveram detecção de RNA de IDUA nas duas regiões. A mediana pareada mudou de −2,585 para +0,824 log₂ ao variar o mínimo de núcleos. A [patologia canina](https://pubmed.ncbi.nlm.nih.gov/36601751/) reforça envolvimento da retina interna em deficiência sistêmica grave. A quantificação de LIMP2 excluiu o EPR. A fonte da vulnerabilidade humana seletiva continua incerta.

![Glia e sinais de estado nas séries novas](../../../resultados/fase5_ext/rna/glia.png)

**Glia em organoides.** Pelo mesmo painel de classificação, CLRN1 caiu em RPGR D200 e PRPF31 D285. Nos três subclones USH2A D225 e na linhagem USH1C de 35 semanas, os contrastes gliais foram +2,245, +1,268, +0,613 e +0,503 log₂. Em G8, o contraste global foi −0,103 contra +0,613 na classe. O [parecer](PARECER.md) mostra que a seleção SOX9/VIM combinada com omissão de um organoide também permite sinal negativo em G8. As séries constituem fontes externas de discordância. Uma diferenciação em USH2A e duas linhagens confundidas com a condição em USH1C impedem inferência populacional. STAT3, LDHB e TXNIP também variam com classe ou origem. Abundância de RNA não mede atividade metabólica.

### Regenerar células funcionais

Em [Lee](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937340/), transferência de proteína PROX1, RNA glial e alteração de acuidade são medidas diferentes. Em rd10, os contrastes médios de acuidade passaram de +0,1223 em P35 para +0,0017 em P60. Nos dois sistemas humanos de ASCL1, ao equalizar a profundidade esperada de leitura, o excesso de perfis com marcadores neuronais diminuiu. A detecção de suporte GLUL/RLBP1/SLC1A3 foi rara até nos controles. Em YAP murino, um único arquivo reuniu todos os perfis bipolares positivos do controle. O resultado não sustenta uma sequência obrigatória de estados.

A [comparação de espécies e vias](../GLIA_RNA.md) inclui NFI, Notch e YAP/TAZ. Os dados não ligam, na mesma linhagem, quiescência, reatividade, ciclo, maturidade, manutenção do suporte e função no circuito. Não estimamos taxas de transição a partir de fotografias transcriptômicas. No [transplante de Hirami](https://pubmed.ncbi.nlm.nih.gov/38065067/), o critério primário de sobrevida é estrutural às 52 semanas. A emenda do protocolo corrigiu a direção do limiar de estímulo de campo total (FST). Em duas pessoas, persistência anatômica por 104 semanas não estabeleceu integração funcional local.

### Recuperar função por via alternativa

O [PIONEER](https://pubmed.ncbi.nlm.nih.gov/42842903/) foi aberto, com dez participantes e objetivo primário de segurança. Houve uma oclusão arterial ocular transitória de intensidade grave. Sete tiveram aumento de sensibilidade, seis alcançaram o corte retrospectivo de 0,6 log e o patrocinador relatou mudança favorável em tarefas com óculos para quatro dos oito avaliados. **Entre zero e quatro pessoas podem ter apresentado ambas as melhoras documentadas.** Os totais não identificam sequer o sinal da associação. O relato de 2021 pertence ao programa. Resolução espacial e temporal, localização, mobilidade, autonomia, dependência de dispositivo e durabilidade devem permanecer separadas. A qualidade do circuito residual é um modificador plausível, ainda sem estimativa.

## 4. Quais hipóteses perderam força

Falharam no escopo testado a implicação determinística entre tráfego e sinal de luz, a superioridade do modelo ampliado sobre a média na transferência observada, a proporcionalidade da glicose tecidual como melhor previsão de ATP em P4, a queda tardia uniforme de CLRN1 e a estabilidade do contraste bipolar de YAP entre arquivos. O ganho de B para M3, o viés regional de IDUA e a proporcionalidade NAD+–ATP ficaram inconclusivos. O registro de [negativos](RESULTADOS_NEGATIVOS.md) conserva também a falha de transferência de McKee, a ausência de ganho da decomposição e os resultados de YC-001.

## 5. Reprodutibilidade e decisões de passagem

| Etapa | Estado | Evidência e alcance |
|---|---|---|
| G0 · base | PASSOU | [Ancestralidade e inspeção de trabalhos anteriores](REVISAO.md). |
| G1 · regressão | PASSOU | 78 e 82 arquivos históricos conferidos. Reajuste de cinco recortes de Roushar e recontagem do atlas. |
| G2 · proveniência | PASSOU | [Fontes](FONTES.csv), [manifestos](../../../manifests/fase5_ext/), hashes e unidades. Licenças não declaradas ficaram explícitas. |
| G3 · protocolo | PASSOU | [Planos locais](PROTOCOLOS/) anteriores aos cálculos principais, com exposição prévia e adendos exploratórios identificados. |
| G4 · execução disponível | PASSOU | [Derivados](../../../resultados/fase5_ext/) e [registro de execução](../../../manifests/fase5_ext/execucao.txt). |
| G4 · Light de Chen, OCT-980 e RUSH2A | BLOQUEADO | Ausência de tabelas finais ou de acesso autorizado. |
| G5 · ganho preditivo transferível de RHO | FALHOU | O critério de ganho não foi satisfeito. O contraste B−M3 é incerto e M3 errou mais que a média nas 20 posições retidas. |
| G5 · replicação biológica em cones, linhagens e circuito | BLOQUEADO | A reserva de estudos e os diagnósticos de incerteza foram executados. Ainda faltam unidades independentes com os desfechos necessários. |
| G5 · estimar eficácia clínica | NÃO APLICÁVEL | Nenhum ensaio clínico foi conduzido pelo projeto. As séries disponíveis não dão base para eficácia comparativa. |
| G6 · crítica | PASSOU | [Revisor computacional distinto](PARECER.md), conferência de vazamento, reimplementação e objeções incorporadas. Revisão humana externa pendente. |
| G7 · reprodução | PASSOU | [90 testes, nova execução em cópia limpa e painel offline](REPRODUZIR.md). Sem diferença nos arquivos regenerados com o cache verificado. |
| G8 · decisão | PASSOU | Quatro perguntas discriminantes abaixo. Sem extrapolação terapêutica. |

## 6. Quatro hipóteses que justificam o próximo investimento

A [matriz de 15 percursos](MECANISMOS.csv) acompanha contexto genético, defeito, estado celular, degeneração, reserva e oportunidade de teste. ED indica evidência experimental direta no sistema, AS associação, HP hipótese, EX extrapolação e SIM simulação. A classificação é por ligação. Não se deduz uma causa universal de RP.

| Prioridade | Hipótese e fundamento | Resultado que a enfraqueceria |
|---|---|---|
| 1 · Preservação em RHO | A diferença entre tráfego e sinal depende em parte da fração de pigmento competente e do acoplamento no hospedeiro. A164V e L125R separam explicações de atividade basal e sinal sob luz. | Em painel independente, a resposta por quantidade de pigmento e o ganho sobre o escuro concordam com o tráfego em diferentes sistemas, dentro da incerteza experimental. |
| 2 · Energia de cones | A perda de função pode surgir apesar de ATP tecidual mantido, com dependência de uso dos substratos por classe e estágio. Sustentação parcial pelos explantes e pelos contrastes TXNIP/LDHB. | Em condições reservadas com inversão da oferta relativa dos substratos, o ATP total prevê a função tão bem quanto as medidas específicas de cones com margens de equivalência definidas antes da análise. |
| 3 · Processamento de IDUA | A fração de transcrito canônico de Arg100Gly pode limitar a enzima local apesar da atividade alta da construção codificante. | Em contexto retiniano pareado, junções, proteína ativa e degradação do substrato permanecem preservadas ou variam independentemente do processamento. |
| 4 · Estado glial | O estado inicial de suporte e reatividade modifica a passagem de marcadores neuronais para maturação e integração. O tempo de Lee e os sinais instáveis de ASCL1 e YAP justificam medir essas etapas. | Em linhagens e diferenciações reservadas com captura comparável, o estado inicial não acrescenta previsão de destino e transmissão sobre estágio, genótipo e intervenção, com precisão suficiente para afastar o ganho relevante. |

## 7. Análise decisiva e roteiro

O teste executável de maior valor é o [protocolo congelado de Chen](../../fase4/PROTOCOLOS/RHO.md). Manter Light final como desfecho primário, verificar a escala, referência e C264F, omitir posições inteiras e reter segmentos na sensibilidade. A comparação principal é B contra B com tráfego. Exigir limite inferior do intervalo acima de zero e direção coerente por segmento. Dark e abundância são desfechos separados. Não selecionar as nove discordâncias para definir o teste. Como ensaio discriminante posterior, o maior valor seria medir na mesma plataforma a quantidade de pigmento funcional, atividade no escuro e resposta evocada em um painel independente, incluindo controles concordantes. Isso separaria defeito de quantidade, sinal basal e acoplamento.

| Horizonte | Entrega e decisão |
|---|---|
| 30 dias | Verificar acesso oficial a S02 e dicionário, apêndice de PIONEER e condições de elegibilidade do JAEB. Usar as [minutas de Chen](../MINUTA_CHEN.md) e [RUSH2A](../MINUTA_RUSH2A.md) apenas com autorização de contato. |
| 90 dias | Se S02 chegar, auditar esquema e executar o protocolo sem recalibração no teste. Se a tabela continuar inacessível, preservar o bloqueio e procurar outro ensaio quantitativo de sinalização com origem independente. Para RNA, selecionar novas diferenciações antes de repetir o contraste. |
| 180 dias | Buscar validação em sistema distinto com medidas ligadas por cone ou tecido, testar as discordâncias de pigmento e reavaliar a disponibilidade anunciada no PMC para 30/04/2027. Se o acesso RUSH2A estiver regularizado, aplicar a versão 1.0.1 com partição por participante e persistência basal. Reportar o que permanecer bloqueado. |

## 8. O que comprar

**Nada por enquanto.** O XLSX de Chen tem alto valor científico, mas o acesso ao artigo isolado pode não incluí-lo. O apêndice de PIONEER ajudaria a auditar duração, treinamento e perdas. A concordância exige ainda resultados conjuntos. Não foi possível verificar preço oficial nem garantir que uma compra entregaria essas entradas. Os livros considerados servem de referência metodológica. Não há evidência de que incluam as matrizes faltantes. [Títulos, DOI, alternativas gratuitas e critérios de aquisição](PENDENCIAS_ACESSO.md).
