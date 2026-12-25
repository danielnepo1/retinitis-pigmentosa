# Protocolo H01 · metabolismo exploratório

Definido após auditoria dos resultados históricos e leitura das fontes, antes de executar o modelo da Fase 4. Não é pré-registro nem análise cega. Sem ajuste a seres humanos.

Pergunta: distinguir escassez de substratos, limitação redox e capacidade de utilização em cones remanescentes. Fontes primárias: Xue et al. 2021 PMID33847261, Athanasiou et al. 2017 PMID28065882, Ozaki et al. 2020 PMID32312889; NCT05748873 é registro de segurança e não fornece eficácia. RNA e distância na rede não serão tratados como fluxo.

Modelos: M0 produção constante de ATP, sem estados de carbono/redox; M1 substratos com redox tamponado; M2 redox com precursor tamponado; M3 combinação de substratos e redox; M4=M3 com capacidade de utilização modificável. M4 é motivado pela necessidade de LDHB e pela insuficiência de melhoria mitocondrial isolada em Xue; não constitui mecanismo identificado de TXNIP.

Estados normalizados: G glicose, L lactato, P precursor C3, C carbono C3 descarregado, N NAD oxidado, H NAD reduzido, A ATP e D ADP. Tempo em unidade arbitrária tau. Sem conversão para mM, minutos, visão ou sobrevida. Reações reduzidas: G+2N+2D→2P+2H+2A; L+N→P+H; P+H→L+N; P+H+yD→C+N+yA; A→D. Última oxidação é uma aproximação lumped, não estequiometria completa do TCA/ETC. M1 elimina N/H; M2 tampona P e registra apenas redox/adenilato. Reações limitadas pela disponibilidade a cada subpasso; manter 2G+L+P+C e A+D, além de N+H nos modelos explícitos. As reservas iniciais representam um bolus fechado, não suprimento crônico in vivo.

Parâmetros e distribuições são assumidos, não estimados: G,L em 0,1–2; Ntotal em 0,2–2; fração oxidada 0,2–0,9; vG,vL,vO em 0,1–1; demanda em 0,05–0,5; y em 1–3; reversão vR em 0,01–0,2; K=0,3. ATP inicial 0,4; D=0,6; P=0,2. Amostragem uniforme independente PCG64 semente 20261224, n=256. Todas as escolhas são testes de estresse. Nenhum parâmetro fisiológico é identificável por estes dados heterogêneos.

Cenários pareados: nulo, duplicar reservas de substratos, duplicar pool NAD, duplicar ambos, duplicar capacidade vL/vO; avaliar A final e ATP consumido acumulado em tau=4. Relatar quantis 2,5/50/97,5, frações de direção e interação pareada. Não chamar quantis de IC clínico. Sensibilidade global por Spearman de entradas independentes, sem inferência causal; relatar degenerescências e comparação dt=0,02 versus0,01.

Diagnóstico sintético separado: gerar A final em grade G/L, treinar regressão linear nos G baixos, reter G altos integralmente; comparar M0 (média treino), regra linear de substratos e equação geradora. É teste de extrapolação numérica sob modelo conhecido, sem validação biológica. Adicionar nulo constante e confirmar que complexidade não ganha artificialmente. Não usar RNA para calibrar.

Refutação: dentro da mesma espécie, genótipo, idade e preparação, medir conjuntamente entrada/saída glicose/lactato com rastreio isotópico, NAD+/NADH calibrado, ATP/ADP calibrado e função de cones repetida. Falta de resgate funcional apesar do resgate energético refuta a ligação direta energia→função, não a conservação. Comparar lactato versus piruvato ± redução LDHB e capacidade respiratória para separar M1/M3/M4. Não estabelecer limiar universal nem benefício adicional clínico com os dados disponíveis.

Limites operacionais: biblioteca padrão+NumPy/SciPy locais; apenas fontes públicas agregadas, sem API paga/crédito, dados restritos ou processamento oneroso. Não alterar históricos. Resultados e testes novos isolados; comandos e versões serão registrados no manifesto.
