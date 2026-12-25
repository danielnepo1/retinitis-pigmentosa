# Recuperação funcional e acesso longitudinal

**O protocolo de transplante mede sobrevida anatômica e segurança como objetivos primários. A série de optogenética não informa se melhorar no teste de sensibilidade identifica quem melhorou em tarefas.** São duas limitações de atribuição distintas. [Protocolo da análise](PROTOCOLOS/RHO_CLINICA.md) · [Onze domínios de H08–H10](../../../resultados/fase5/clinica/matriz.csv) · [Revisão da primeira edição](../CLINICA.md)

## H09 · o que o estudo de Hirami se propôs a detectar

Obtivemos o [pacote oficial v1 de Hirami](https://doi.org/10.17632/963bbxfx9s.1), incluindo os dois protocolos, o quadro de emendas e dois planos estatísticos em inglês. Os cinco hashes conferem com o catálogo. O estudo jRCTa050200027 é aberto, de braço único, sem randomização, com duas pessoas. O plano estatístico final (SAP 2.0, 06/09/2022, §§3–4, 9 e 10) inclui quem recebeu ao menos parte do transplante e prevê descrição individual sem testes nem intervalos de confiança. Aqui se publicam somente a auditoria das definições e os resultados agregados já públicos.

| Questão | Versões e seções verificadas | Consequência |
|---|---|---|
| Persistência do tecido | Protocolos 1.5.1 (15/05/2020) e 2.3 (05/09/2022), §6.1. Aumento ≥10% na espessura máxima por OCT no local do enxerto às 52 semanas, excluídos edema, membrana pré-retiniana e afins. Referência adjacente admitida se o basal no local não puder ser registrado. | Critério estrutural. A referência espacial pode variar. Não identifica sinapse ou saída elétrica. A segurança do produto é o outro desfecho primário. |
| Sentido do limiar de estímulo de campo total (FST) | O texto de 1.5.1 e o quadro de 2.2 usavam aumento do limiar em uma das cores para melhora. A emenda 2.2 → 2.3 explicita correção de erro. Na versão final, **diminuição** em uma cor basta para melhora nesse teste. Há regras para a transição de não mensurável a mensurável e para teste inviável. | Ler só a primeira versão inverteria o sentido do FST. A emenda não demonstra manipulação nem esclarece a exposição a resultados na data da mudança. |
| Campo e tarefas | §6.2, pp. 17–18. Mudança na média dos desvios (MD) de Humphrey passou de ≥3 para >3 dB. O texto final remete a mudança <3 dB ou medida inviável aos demais testes e deixa exatamente 3 dB sem regra inequívoca. FST, monitor e reconhecimento de letras já constavam do SAP 1.0 (15/06/2020). | Nesse caminho secundário, melhora em pelo menos dois dos três testes ou ausência de piora no olho tratado com piora em pelo menos dois no outro olho pode contar como sucesso. A regra permite uma classificação favorável sem ganho absoluto. O olho contralateral não é controle randomizado. |
| Local e duração | A microperimetria, inclusive sensibilidade na área implantada, é exploratória (protocolo §11.2 e SAP 2.0 §10). A segurança do procedimento é secundária. | No [artigo](https://pubmed.ncbi.nlm.nih.gov/38065067/), persistência em OCT por 104 semanas e ausência de ganho microperimétrico local inequívoco coexistem. FST de campo total não localiza a origem da percepção. |

O campo visual, a acuidade, a localização espacial e a autonomia não são intercambiáveis. Não readjudicamos pacientes, não inferimos resultado da regra em cada pessoa e não resolvemos a discrepância 52/104 semanas da lista de eventos do suplemento. [Arquivos e hashes](../../../manifests/fase5_ext/planos.csv) · [Verificação dos trechos](../../../scripts/fase5_ext/planos.py)

## H10 · quanto se pode inferir da sobreposição?

No [PIONEER](https://pubmed.ncbi.nlm.nih.gov/42842903/), dez participantes, estudo aberto, pior olho e óculos de estimulação. Segurança era o objetivo primário. Houve 34 eventos oculares em nove pessoas, incluindo uma oclusão transitória da artéria central da retina, de intensidade grave. O termo publicado não basta para classificar gravidade regulatória. Sete aumentaram a sensibilidade e seis atingiram a redução de 0,6 log no limiar, **corte retrospectivo**. O [registro](https://clinicaltrials.gov/study/NCT03326336) inclui medidas com e sem dispositivo e não fornece resultados depositados. O [caso de 2021](https://pubmed.ncbi.nlm.nih.gov/34031601/) pertence ao programa. Seu treino e seus acertos não constituem uma série adicional.

O [patrocinador](https://www.gensight-biologics.com/wp-content/uploads/2026/10/GENSIGHT-BIOLOGICS-PR-NEJM-Optogenetics-vdef.pdf) descreveu mudanças favoráveis em algumas tarefas com óculos em quatro dos oito avaliados. A definição composta de tarefas é menos precisa que o corte de FST. Assumindo a mesma série de dez e sem impor coincidência temporal, entre **zero e quatro** dessas quatro pessoas podem estar entre as seis que atingiram o corte de FST. Não é possível estimar a concordância pelos dois totais.

Se A ≥ 0 é o número que atingiu o corte de FST e B o total com melhora comportamental, a interseção possível vai de max(0, A+B−10) até min(A,B). A tabela completa logicamente o desfecho nos dois sem avaliação, sem lhes atribuir uma resposta observada. A diferença é a fração com melhora nas tarefas entre os seis que atingiram o corte menos a fração entre os quatro restantes, em pontos percentuais.

| Melhoras hipotéticas nos dois ausentes | Total com melhora em tarefas | Também atingiram o corte de FST | Diferença compatível (pp) |
|---:|---:|---:|---:|
| 0 | 4 | 0 a 4 | −100 a +66,7 |
| 1 | 5 | 1 a 5 | −83,3 a +83,3 |
| 2 | 6 | 2 a 6 | −66,7 a +100 |

O sinal da associação permanece indefinido em todos os cenários. Estes limites são algébricos. Não estimam probabilidades, efeito do tratamento ou intervalos amostrais. A entrada mínima é uma tabulação agregada autorizada de FST × tarefa na mesma visita e condição do dispositivo, com denominadores de perdas e proteção de células pequenas. O apêndice pode esclarecer as definições sem conter esse cruzamento. [Entrada](../../../manifests/fase5_ext/pioneer.csv) · [Cálculo](../../../resultados/fase5_ext/clinica/limites.csv)

## H08 a H10 · reserva neural

A seleção por preservação de camadas internas no PIONEER e de tecido residual na região do enxerto em Hirami restringe a faixa observável. Em [Lee](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937340/), a perda do efeito no rd10 tardio pode refletir tanto falta de reserva quanto destino e sobrevida celulares. A análise de [ASCL1 e YAP](RNA.md) separa expressão neuronal e perda de suporte. Nenhuma dessas fontes estima isoladamente o papel do circuito residual. Para testar modificação, seria necessário comparar previsões de tarefas previamente especificadas com e sem medida basal de transmissão, respeitando estágio, treino, dispositivo, visitas e validação por indivíduo. Não foi estimado um escore de reserva.

## 5G · RUSH2A

A página atual do [JAEB](https://public.jaeb.org/ffb/view/RUSH2A) mantém as instruções e os arquivos de [solicitação](https://s3.amazonaws.com/publicfiles.jaeb.org/FFBRUSH2448MSecondaryResearchRequestForm.docx) e [governança](https://s3.amazonaws.com/publicfiles.jaeb.org/GovDoc7.pdf) são idênticos por SHA-256. Reutilizar a [minuta pronta para revisão](../MINUTA_RUSH2A.md), o [contrato sintético](../../../scripts/fase4/rush_contract.py) e o [protocolo v1.0.1](../../fase4/PROTOCOLOS/RUSH2A.md). A análise usaria o olho de estudo original e somente preditores basais, comparando persistência, modelo basal e acréscimo da sensibilidade nos pontos de transição, com partição por participante. O desfecho é a área da zona elipsoide aos 48 meses em mm². A análise publicada de [sobreposição](https://pubmed.ncbi.nlm.nih.gov/42986169/) não responde à questão incremental. As condições de acesso continuam [pendentes](PENDENCIAS_ACESSO.md). Zero pessoas analisadas no projeto. Nenhum contato ou termo assinado.
