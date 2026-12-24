# H01 · metabolismo: teste de hipóteses condicionais

**As fontes apoiam investigar disponibilidade e utilização de energia, mas não identificam um limiar metabólico universal nem benefício adicional clínico.** O modelo novo é um experimento computacional normalizado. Nenhum valor simulado é concentração em cones, duração de efeito humano ou ganho visual.

[Protocolo congelado](PROTOCOLOS/METABOLISMO.md) · [Código](../../scripts/fase4/metabolismo.py) · [Resultados](../../resultados/fase4/metabolismo/) · [Proveniência](../../manifests/fase4/metabolismo_fontes.csv)

## Auditoria e reavaliação

Foram lidos README, método, scripts e tabelas de `simulacoes/`, `padroes-matematicos/redes/` e `resultados-negativos/`; os históricos permanecem inalterados. Na Fase 3, H01 assume substituibilidade de substratos por construção. O ganho cai ao exigir ambos; H01 + H03 muda de interação conforme a dependência escolhida. Monte Carlo de parâmetros arbitrários mede dependência das equações, não frequência de resposta em pacientes.

M04 não mediu metabolismo: a regra de degrau ajustada nos cinco contrastes PDE6B errou mais nos quatro contrastes RP2/PRPF31 (MAE 0,609 versus 0,564 da média). Há uma cultura por grupo/tempo PDE6B, idades de controle ligeiramente diferentes e referências compartilhadas. Não são medidas repetidas nos mesmos cones nem réplicas de pacientes. A inversão após omitir HK2 reforça instabilidade. RNA agregado não estima fluxo, ATP ou perda celular.

M05 não passa a fornecer informação cinética: nenhuma das 24 associações clínicas teve q < 0,05, a associação M04 depende do corte 400/700 e o índice H01 omite LDHB e NXNL1. Ridge por gene omitido é validação interna em uma publicação com 12 grupos; não é validação independente nem estima efeito metabólico. O controle visual positivo testa agrupamento conhecido. A baixa replicação e os negativos permanecem parte da conclusão.

## Fontes diretas e comparabilidade

| Fonte | Espécie, tecido, tempo, genótipo, intervenção | O que mede | Lacunas e negativos |
|---|---|---|---|
| Xue (2021), PMID 33847261 | Camundongo; cones P20 rd1/Pde6b em explante; AAV ao nascimento; incubação de 12 min | PercevalHR ATP:ADP fluorescente normalizado; iGlucoSnFR; meios com aproximadamente 15 mM de glicose, 20 mM de lactato ou 10/20 mM de piruvato | Sem ATP absoluto, NAD+/NADH calibrado ou fluxo isotópico; aproximadamente três imagens por retina, sem tratá-las como animais independentes; metabolômica de cones não reprodutível |
| Xue (2021), outras análises | rd1 em P50, rd10 em P130 e Rho−/− em P150; Txnip e variantes ± siLdhb | Sobrevida de cones e optomotor; reporter energético em outra preparação/idade | siLdhb remove aumento ATP:ADP em lactato, não em piruvato; Txnip reduz reporter no meio rico em glicose; LDHB isolada não salva; mitocôndrias melhores não bastam; ERG rd10 sem efeito; Rho−/− em P240 sem resgate significativo |
| Ozaki (2020), PMID 32312889 | Camundongo WT/Sarm1−/−; explante com CCCP a 50 µM por 24 h; Rho−/−Sarm1−/− em análises de função | NADH-FLIM em camada de fotorreceptores n = 4; ERG em ensaio distinto | Fótons NADH não são concentração absoluta nem razão NAD+/NADH. Cultura 661W por 24 h, n = 3, mede MTS/LDH citotoxicidade; LDH liberada não mede fluxo lactato. Não juntar com rd1 em P20 |
| Athanasiou (2017), PMID 28065882 | Células e modelos P23H de roedores; rato P23H-1 tratado P21–P35, ERG P36 | Tráfego rodopsina, ERG, estrutura e morte | Tráfego melhor coexistiu com função pior e morte maior. Não transferir melhora de intermediário para benefício; não calibra modelo energético |
| NCT05748873, PRODYGY | Humanos; SPVN06 AAV-RdCVF-RdCVFL; fase 1/2; 33 participantes efetivos; atualização em 15/05/2026 | Segurança e tolerabilidade em 12 meses como desfecho primário; função secundária planejada | Sem resultsSection na cópia consultada. Não equivale a ensaio de Txnip nem fornece efeito estimável |

A busca pública limitada incluiu PubMed `retinitis pigmentosa cone lactate glucose NAD ATP metabolic flux isotope tracer` (zero resultados; expressão excessivamente restritiva), depois `("retinitis pigmentosa"[Title/Abstract]) AND (metabolic flux OR isotope OR NAD OR lactate)` e fontes previamente citadas pelos PMIDs 25957687, 32312889 e 33107823. Não é revisão sistemática nem prova de inexistência de dados. PMID 25957687 descreve mecanismo RdCVF/BSG1/GLUT1; sem texto integral aberto recuperado aqui, não se extraíram taxas. PMID 33107823 trata NMNAT1/SARM1, com modelo diferente; não foi usado como calibração.

**Não foi identificado, nas fontes inspecionadas, um conjunto diretamente comparável com glicose, lactato, NAD+/NADH, ATP, fluxo e função medidos juntos nas mesmas unidades e tempos.** Por isso não houve ajuste nem holdout biológico. Não se digitalizaram gráficos ou fabricaram valores ausentes. Os dados quantitativos publicados acima são condições de ensaio, não parâmetros ajustados.

## Estados, equações e unidades

Todos os estados e parâmetros são normalizados. G é reserva de glicose; L lactato; P precursor C3; C carbono C3 descarregado; N/H pools NAD oxidado/reduzido; A/D ATP/ADP. Tempo tau arbitrário; não converter tau para minutos/anos ou normalizados para mM. Valores iniciais: A = 0,4; D = 0,6; P = 0,2; N = Ntotal × fração oxidada; C = 0. Nenhuma reserva representa célula humana.

As reações reduzidas são as do protocolo. Taxas por tau, com K = 0,3:

```text
jG = vG G/(K+G) D
jL = vL capacidade L/(K+L)
jR = vR P H
jO = vO capacidade D × P/(K+P) × H/(K+H)
jD = demanda A
```

Cada transferência dt × j é limitada aos reagentes disponíveis na ordem G → L → reversão → oxidação → demanda. No M1 omitir fatores/transferências N/H; no M2 omitir P e usar apenas oxidação do H inicial com precursor tamponado; M0 produz A à taxa vO × D, com coeficiente vO constante e D variável. Portanto, o fluxo varia com a disponibilidade de ADP; não é um fluxo constante. Esse modelo não explicita carbono ou redox. Não há balanço de carbono pretendido em M0/M2, pois são modelos com reservatórios implícitos. Em M1/M3/M4, `2G+L+P+C` é constante; nos explícitos redox `N+H` é constante; `A+D=1` em todos.

A reação agregada P + H + yD → C + N + yA representa reciclagem redox e produção energética; **não é balanço completo de elétrons, prótons, oxigênio ou TCA**. y é rendimento abstrato de 1 a 3. Não simula NADase/SARM1, síntese ou quebra de NAD ao longo do tempo, compartimentos, anabolismo, transporte RPE/glia, controle de pH ou função visual. Duplicar NAD significa mudar pool inicial, não prescrever ou modelar uma intervenção molecular específica.

M0 é a referência com coeficiente de produção constante multiplicado pela reserva de ADP; M1 limita substrato; M2 limita pool redox; M3 combina ambos. M4 é a hipótese de modificar capacidade sobre as mesmas equações M3. **M3 e M4 têm as mesmas equações e produzem os mesmos resultados quando a capacidade é igual.** M4 designa a perturbação da capacidade, não um mecanismo adicional identificado pelos dados. Duplicar capacidade é indistinguível de duplicar vL e vO: não acrescentamos um parâmetro livre artificialmente identificado. O cenário de capacidade serve para comparar disponibilidade e utilização; o sinal de Txnip não é ajustado por essa duplicação.

| Classe | Conteúdo |
|---|---|
| Medidos nas fontes | Condições de meio, reporters fluorescentes, contagens e ensaios funcionais em preparações especificadas; não usados como taxas |
| Estimados aqui | Quantis, correlações e erros de cenários/sintéticos; nenhuma estimativa fisiológica |
| Assumidos | Todos os estados iniciais, taxas, rendimentos, saturações, distribuições independentes e amplitude das perturbações; intervalos em parametros.csv |
| Não identificáveis com estas fontes | Taxas metabólicas de cones humanos, contribuição individual de cada via, capacidade separada de vL/vO, relação energia→sobrevida/função, limiar ou efeito adicional |

O bolus fechado pode esgotar e produzir relações finais não monotônicas. Carbono disponível não garante ATP final maior em todo cenário. Isso é propriedade deste sistema fechado e do instante de leitura; não é evidência de dano por substratos em retina.

## Resultados e robustez numérica

Semente 20261224; 256 sorteios uniformes independentes; horizonte de 4 tau; dt = 0,02. Em 25 combinações modelo/cenário, balanços tiveram erro máximo de 4,44×10⁻¹⁴ e nenhum estado negativo. Refinar dt para 0,01 alterou A em até 0,00266 e consumo acumulado em até 0,00714. A validação cobre conservação e integração, sem validar a fisiologia. As diferenças pequenas próximas de zero exigem cautela numérica.

No M3, diferença mediana de A final em relação ao mesmo sorteio sem perturbação: duplicar reservas, +0,00409; duplicar NAD, +0,02124; ambos, +0,04767; capacidade, +0,07217. São frações de pool arbitrário, não porcentagens de efeito clínico. A interação pareada combinado − substratos − NAD + referência teve quantis de −0,00670, +0,00104 e +0,04550: o sentido não é universal. Os quantis são incerteza das escolhas assumidas, não IC de população ou posterior calibrada.

Sensibilidade global de A final M3 por Spearman: demanda, −0,659; vO, +0,443; Ntotal, +0,397; rendimento, +0,231. Esses índices dependem dos intervalos e independência escolhidos; não são decomposição de variância nem análise Sobol. Dez parâmetros e um A final produzem Jacobiano local sintético de posto 1. Isso demonstra insuficiência desse observável, não uma avaliação completa de identificabilidade com todos os estados observados.

No diagnóstico sintético, 48 pontos com G ≤ 1 treinam e 48 com G > 1 ficam retidos. A média do treino teve MAE 0,06418; a regra linear de substratos, 0,11277. A equação usada para gerar o alvo teve erro 0, uma checagem tautológica; **não demonstra superioridade preditiva mecanística**. No nulo constante, média e regra linear tiveram erro ≤ 1,12×10⁻¹⁶. O diagnóstico mostra que extrapolar uma relação de substrato pode piorar a referência simples, mesmo quando se conhece o gerador. Nenhum valor de RNA entrou nessa avaliação.

## Previsões que podem ser contrariadas

Se a limitação for disponibilidade, elevar substrato deve elevar fluxo energético sob capacidade/redox suficientes; caso entrada aumente sem fluxo/ATP, M1 fica insuficiente. Se for pool redox, aumentar precursor com NAD limitado não deve reproduzir aumentar pool disponível; medir NAD+/NADH calibrados e fluxo separa essas explicações. Se for capacidade de lactato, reduzir LDHB deve bloquear a resposta ao lactato, poupando relativamente a resposta ao piruvato; medir ambos com capacidade respiratória distingue o bloco de utilização da oferta. Essas previsões são condicionais ao contexto de cones vivos, não universais nem extrapolações clínicas.

O estudo discriminante deve preservar espécie, tecido, idade, genótipo, meio, intervenção e réplica biológica; emparelhar energia e função no mesmo sistema e reservar uma linhagem/experimento inteiro antes de ajustar. Rastreio isotópico glicose/lactato, NAD+/NADH e ATP/ADP calibrados mais função de cones seriam mais informativos que RNA adicional. Falha de preservação funcional com melhora energética refuta a ligação simples energia→função. A quantidade de réplicas deve vir da variabilidade biológica piloto, não da contagem de imagens.

## Reprodução e limites operacionais

```sh
python3 -m unittest discover -s tests/fase4 -p 'test_metabolismo*.py' -v
python3 scripts/fase4/metabolismo.py
```

Seis testes unittest passam: limites/negatividade, balanços, ausência de produção com taxas nulas, modelos reduzidos, equivalência capacidade/taxas, refinamento e nulo sintético. As tabelas de resultados têm SHA-256 no manifesto de execução. O manifesto de fontes registra URL, data de acesso em UTC, licença, caminho do cache externo e hash do material consultado. Os artigos e snapshots permanecem em /workspace/scratch/metab, fora do repositório. Fontes coletadas por PubMed/PMC, EuropePMC e API pública ClinicalTrials.gov; sem serviço pago ou crédito. Uma tentativa de XML em elifesciences retornou HTML e foi descartada; EuropePMC para Xue teve timeout, resolvido por PMC OAI com concatenação de trechos. Uma primeira execução gerou CSV e falhou ao localizar protocolo depois de sua mudança de pasta; a execução repetida com caminho correto foi concluída. Não foram alterados scripts ou resultados históricos. O modelo não fornece aconselhamento clínico.
