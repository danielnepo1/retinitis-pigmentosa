# Retina Lab Engine v1.0

Centro local de pesquisa computacional sobre retinose pigmentar. **Análises** reprocessa derivados públicos versionados. **Experimentos** gera cenários sintéticos pareados para examinar premissas. A distinção permanece no protocolo, nos resultados e na bancada. Nenhum cenário demonstra recuperação visual ou indica tratamento.

[Relatório e prioridades](RELATORIO.md) · [Base](BASE.md) · [Auditoria independente](AUDITORIA.md) · [Referência numérica](../../resultados/lab/reference.json)

## Primeira execução

Use a raiz desta revisão em Linux com Python 3.12. O núcleo e a interface funcionam sem rede, serviço de IA, instalação externa ou compilação de JavaScript. O servidor é individual e não tem autenticação própria. Mantenha-o em localhost ou atrás de um acesso privado autenticado.

~~~sh
python -m retina_lab verify
python -m retina_lab serve
~~~

Abra **http://127.0.0.1:3000**. Em **Bancada**, escolha A e consulte a evidência. Abra **Configurar simulação**, mantenha a semente 42 e execute. Em **Alterar configuração**, troque o incremento de 0,35 para 0. Compare os contrastes. O deslocamento de tráfego desaparece sem deslocar o sinal. Veja em **Análises** os dados de Scott que motivam a pergunta. As ilustrações do projeto são desenhos conceituais, sem conteúdo de microscopia ou de participantes.

Em **Projetos**, veja H01–H10, as hipóteses rivais, os bloqueios e a prioridade de investigação. Em **Caderno**, filtre os 70 registros, examine os protocolos, o atlas e o histórico local. Em uma execução, confira a dispersão por tempo, os controles, o registro de eventos e a proveniência. A reexecução verifica o hash com uma computação nova. Exportar baixa um pacote ZIP para reprodução.

## CLI

~~~sh
python -m retina_lab catalog
python -m retina_lab index
python -m retina_lab plan
python -m retina_lab reanalyze A
python -m retina_lab reanalyze B
python -m retina_lab reanalyze C
python -m retina_lab run protocols/lab/A.json
python -m retina_lab run B --mechanism M2 --strength 0.5 --seed 17 --replicas 16
python -m retina_lab run C --until 2
python -m retina_lab history
~~~

Copie os identificadores de 64 caracteres da saída, substituindo ID, ID1 e ID2. Compare apenas execuções completas da mesma família no mesmo ambiente.

~~~sh
python -m retina_lab resume ID
python -m retina_lab replay ID
python -m retina_lab compare ID1 ID2
python -m retina_lab export ID pacote.zip
~~~

Para um novo protocolo, copie [A](../../protocols/lab/A.json), [B](../../protocols/lab/B.json) ou [C](../../protocols/lab/C.json) para fora da pasta congelada. Use JSON ou, opcionalmente, YAML com PyYAML 6.0.3 instalado em ambiente virtual por `python -m pip install -r retina_lab/requirements.txt`. O arquivo precisa ser válido antes das opções da CLI. Campos editáveis nesta edição:

| Campo | Valores admitidos |
|---|---|
| seed | Inteiro de 0 a 2147483647 |
| resource_budget.replicas | 2 a 32 |
| intervention_or_parameter_change.strength | 0 a 0,5 em A e C. 0 a 1 em B |
| mechanism | M0 a M4 em B |
| observation_schedule | Inteiros crescentes de 0 a 4, incluindo os extremos |

As três perguntas, unidades, controles e planos analíticos ficam vinculados ao modelo. Outra pergunta exige implementar e versionar o respectivo contrato e testes. O laboratório não ajusta modelos novos com o conjunto de teste. Os dados públicos já conhecidos servem à reprodução retrospectiva. Não importe dados reservados neste ambiente. Um ajuste futuro com resultado inédito precisa de avaliador separado e armazenamento segregado.

## Arquitetura, identidade e retomada

1. [Evidências](../../retina_lab/evidence/registry.py) liga os adaptadores a hashes [congelados](../../manifests/lab/inputs.json). Arquivos herdados preservam a proveniência da [continuidade](../fase5/continuidade/FONTES.csv). A aplicação não baixa matrizes. Os painéis HTML anteriores permanecem disponíveis sem modificação.
2. [Biologia](../../retina_lab/biology/state.py) inicializa uma unidade virtual por réplica e cópias pareadas entre condições. Cada cenário tem transições explícitas. Quantidades desconhecidas ficam ausentes. Veja as [fichas](RELATORIO.md).
3. [Desenho](../../retina_lab/core/experiment.py) aceita exclusivamente combinações verificadas, com unidades, orçamento e instrumentos compatíveis. O motor congela uma cópia do plano antes da primeira etapa.
4. [Instrumentos](../../retina_lab/equipment/registry.py) observam somente o canal contratado. Os [leitores](../../retina_lab/equipment/archive.py) verificam os arquivos originais de derivados. Não há instrumentos biologicamente calibrados nesta edição.
5. [Agendamento](../../retina_lab/core/scheduler.py) usa fila serial, trava local e substituição atômica por etapa. Ordem fixa de tempo, instrumento e unidade. O basal precede a intervenção, cada lote virtual ocupa um turno, e cada etapa termina antes da seguinte. Não há espera biológica real. O servidor local processa um trabalho de simulação por vez. O orçamento limita leituras e réplicas, sem reserva física de RAM ou escalonador distribuído.
6. [Análise](../../retina_lab/analysis/validation.py) usa apenas observações e compara cenários pareados. Os três adaptadores de reanálise mantêm os desenhos históricos. O [planejador](../../retina_lab/analysis/planner.py) ordena prioridades explícitas.
7. [Bancada](../../retina_lab/dashboard/) consome a API local. A API recebe apenas protocolos ou identificadores. Não há rota de edição de valores, pesos, leituras ou decisões.

A identidade inclui a base, os arquivos Python, o ambiente, hashes das entradas e o protocolo completo com versão, estado inicial, mudanças, solver e semente. O conteúdo é serializado em JSON canônico ordenado dentro desta implementação, com SHA-256. Cada fluxo MT19937 é endereçado por semente, família e réplica. Para as leituras entram ainda grupo, instrumento e instante. Manter os endereços comuns entre configurações controla ruído nas diferenças. A agenda não desloca o fluxo. A identidade detecta alterações acidentais e não equivale a assinatura digital.

Em `resultados/lab/runs/`, ignorado pelo Git, cada JSON contém um checkpoint verificável. O log audit.jsonl anota eventos de execução, retomada ou replay, tempo UTC e custo real em segundos fora do conteúdo determinístico. Repetir a identidade reutiliza o registro. Se uma parada anterior ao progresso salvo for solicitada, o motor preserva o histórico e recusa a solicitação. Em caso de interrupção, a última etapa incompleta será recalculada a partir da última barreira persistida. Reinicie o processo após mudar código.

O pacote ZIP de uma simulação inclui código Python, plano, estados, medições sintéticas, versão e hashes. Extraia em uma cópia limpa da [base exata](BASE.md) no mesmo ambiente e execute o comando de LEIA-ME.txt. Os derivados reais ficam na base. O pacote não inclui o painel web, as fontes externas nem dados individuais. Para a distribuição completa use a branch do laboratório.

## Reprodução e fronteiras

~~~sh
python -m unittest discover -s tests/lab -v
python -m retina_lab verify
~~~

A segunda rotina confere [arquivos da distribuição](../../manifests/lab/release.json), reanalisa A–C em armazenamento temporário, roda simulações e replay e compara com a referência. Em ambiente igual, exige hashes idênticos. Entre ambientes, compara métricas, decisões e resumos numéricos com tolerância absoluta de 10⁻¹⁰. Essa equivalência não testa cada ponto da trajetória. A paridade entre plataformas distintas não foi demonstrada. Use Python 3.12.14 em Linux x86_64 glibc 2.41 para a referência.

O teste opcional `PYTHONPATH=. python tests/lab/browser.py` usa Playwright 1.62.0 e Chromium em porta temporária. As regressões anteriores seguem o [procedimento rápido](../fase5/continuidade/REPRODUZIR.md). Os logs documentam a execução sem regeneração dos estudos originais.

## Dependências e interoperabilidade

- O solver discreto conserva o esquema histórico. [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) exigiria justificar uma EDO contínua e testar equivalência. SciPy já integra o ambiente histórico. O núcleo não a exige.
- Os cenários ainda não têm cinética fisiológica e unidades suficientes para reivindicar representação validada em [SBML](https://sbml.org/). Protocolos JSON não implementam [SED-ML](https://sed-ml.org/). O ZIP não é OMEX. A adoção de [BioSimulators](https://github.com/biosimulators/Biosimulators_utils) requer testes de ida e volta de modelos e eventos.
- Não houve importação de [BioModels](https://biomodels.org/). Exigir publicação, licença, versão, unidades e reprodução de referência antes de usar. [OME](https://www.openmicroscopy.org/) é pertinente quando existirem imagens e metadados ópticos autorizados. Os formatos futuros não foram instalados ou certificados.
- A interface inclui Inter latino de @fontsource-variable/inter 5.2.8 ([OFL](../../retina_lab/dashboard/inter-LICENSE.txt)) e símbolos de lucide-static 0.468.0 ([licenças](../../retina_lab/dashboard/lucide-LICENSE.txt)). Não carrega bibliotecas de terceiros em tempo de execução. PyYAML opcional usa licença MIT. A base histórica não concede uma licença geral de redistribuição de estudos.
