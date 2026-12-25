# Base científica, revisão adversarial e limites da validação

**24/12/2026 UTC** · [Parecer da revisão independente de código](PARECER.md) · [Execução registrada](../../../manifests/fase5_ext/execucao.txt) · [Resultados desfavoráveis](RESULTADOS_NEGATIVOS.md)

## G0 e G1 · continuidade verificada

Antes de abrir os novos estudos, a consulta aos ramos remotos, às solicitações de integração e às tarefas abertas do repositório identificou os [PRs 1](https://github.com/danielnepo1/retinose-pigmentar/pull/1) e [2](https://github.com/danielnepo1/retinose-pigmentar/pull/2), sem outra issue aberta na busca. O segundo já continha uma edição da Fase 5. As três referências, em ordem de ancestralidade, foram conferidas por Git. A produção desta edição ocorreu em `fase5/continuidade-mecanismos`, sem integração automática.

| Referência | SHA de partida confirmado |
|---|---|
| `main` | `23294062f00d866585d77c7fdd13ec27471844ac` |
| `fase4/validacao-independente` | `7d17379eb8b0e39ea34db42ad236c0f2815e3b6f` |
| `fase5/validacao-funcional` | `84d64f32c2544dd3ed70c8649af5b987bbb103fe` |

A edição usada como base já continha 15 commits após a Fase 4. Não havia `AGENTS.md` aplicável. Foram examinados o README e as regras de privacidade, a documentação e as tabelas exigidas da [Fase 4](../../fase4/), seus cinco [protocolos](../../fase4/PROTOCOLOS/), o registro de hipóteses, as revisões, as minutas e os resultados da [primeira edição da Fase 5](../RELATORIO_FINAL.md). Mantivemos os 78 arquivos congelados da Fase 4, os 82 da edição inicial da Fase 5 e os resultados de RPGR, IDUA, Lee e Wögenstein já disponíveis. A continuidade tem seu próprio diretório para manter reproduzíveis os arquivos e inventários históricos.

~~~sh
git ls-remote origin 'refs/heads/*'
git merge-base --is-ancestor 23294062f00d866585d77c7fdd13ec27471844ac 7d17379eb8b0e39ea34db42ad236c0f2815e3b6f
git merge-base --is-ancestor 7d17379eb8b0e39ea34db42ad236c0f2815e3b6f 84d64f32c2544dd3ed70c8649af5b987bbb103fe
git merge-base --is-ancestor 84d64f32c2544dd3ed70c8649af5b987bbb103fe HEAD
git diff --exit-code 7d17379 HEAD -- docs/fase4 scripts/fase4 tests/fase4 manifests/fase4 resultados/fase4
git diff --exit-code 84d64f3 HEAD -- Painel.html scripts/fase5 tests/fase5 resultados/fase5 manifests/fase5 docs/fase5/PROTOCOLOS
~~~

A auditoria recontou 96 genes, 73 estritos, 480 pares principais de 46 genes e nenhuma periodicidade espectral sustentada. O reajuste alternativo de Roushar em 86 posições deu ganho −0,001539602 e concordou com as previsões depositadas nos cinco recortes. Os testes de McKee, a deduplicação RDH12, os contrastes de RPGR e o contrato sintético de RUSH2A foram preservados e verificados no escopo de regressão. Não se refez todo o processamento da coleção histórica.

## G2 a G4 · quem fez o quê e em que ordem

| Nível | Responsabilidade e método | Ponto de controle |
|---|---|---|
| N0 · organização | Coordenação e scripts de inventário, versão e apresentação | Preservar as primeiras 53 entradas e seus estados, incorporar 17 novas e explicitar os nove bloqueios. |
| N1 · recuperação | Coordenação e responsáveis dos eixos. GitHub, PubMed, ClinicalTrials.gov, busca bibliográfica e consulta direta aos artigos, registros, depósitos e APIs | Registrar origem e condições de uso. Distinguir tamanho indexado de arquivo obtido e hash de erro HTTP de hash de dados. |
| N2 · engenharia | Coordenação em RHO e clínica. Agentes dedicados de energia, RNA e lisossomos | Referência proteica, escalas, hashes, rótulos e unidades biológicas. Sem atribuir o mesmo indivíduo a dois ensaios. |
| N3 · modelagem | RHO e identificação parcial na coordenação. Agentes de energia e RNA trabalharam de forma paralela. O de lisossomos avaliou o EPR | Definições antes dos cálculos principais, subconjuntos disjuntos por posição, calibração separada e incerteza ou limites descritivos. |
| N4 · crítica | Agente revisor distinto, seguido de integração pela coordenação | Outra implementação de cálculos centrais, busca de vazamento e efeitos de seleção, réplica completa da extensão em árvore Git limpa. |

Os agentes de energia e RNA herdaram o modelo de coordenação. O trabalho de lisossomos usou o perfil `gpt-6.2-sol` com esforço alto. A revisão usou `gpt-6.3-astra` com esforço extra-alto. A coordenação não trocou de modelo a cada ação. Os níveis simples usaram rotinas diretas. Não houve compra, contratação ou serviço pago solicitado. O custo interno de inferência não estava disponível para aferição.

As previsões de armazenamento e os limites de análise estão nos respectivos protocolos. RNA tinha previsão de até 1,1 GB de transferência e 6 GB de memória. Foram 879.616.156 bytes de dados numéricos e pico medido de 4,53 GiB. EPR tinha reserva local de 250 MB e recebeu um TAR de 42.024.960 bytes. Energia reservou 30 MB e usou 377.383 bytes de fontes de cálculo externas. RHO e clínica previram até 150 MB adicionais, incluindo a tese de 10.961.957 bytes e o pacote de 2.275.221 bytes. Não se repetiu a transferência do RDS RPGR. O conjunto Dryad completo e as leituras ENA ficaram fora da aquisição.

| Protocolo e registros locais | O que veio depois da inspeção |
|---|---|
| [RHO e clínica](PROTOCOLOS/RHO_CLINICA.md) `1bfab8a` | A [emenda de escala](PROTOCOLOS/RHO_ESCALAS.md) `b1a9d0e` veio após leitura parcial de Scott e antes de cruzar com Manian. A [sensibilidade](PROTOCOLOS/SENSIBILIDADE_RHO.md) `daeb0f7` já conhecia os resultados, mesmo tendo sido confirmada antes do commit dos CSV. Os totais clínicos anteriores eram conhecidos. |
| [Energia](PROTOCOLOS/ENERGIA.md) `4116579` | Auditorias de escala `5f23b24` e de Arr3 `4adb69c` após inspeção. O braço de Feng virou calibração nesta extensão. Nenhum resultado de Feng foi contado como teste externo novamente. |
| [EPR](PROTOCOLOS/LISOSSOMOS.md) `0d215f3` e `d39d4c4` | Critérios de seleção e controles antes da análise. A comparação de outras doenças é contextual, com fontes e limites próprios. |
| [Glia e RNA](PROTOCOLOS/RNA.md) `aa2e810` | Os contrastes principais foram depositados em `94efa8c`. Alternativa SOX9/VIM, profundidade de captura e omissão de arquivos de YAP em `08ce139` após resultados. |

Os protocolos são retrospectivos e locais. Essa cronologia não constitui pré-registro público cego. Não se usaram as sensibilidades para trocar o desfecho, o denominador ou a direção do teste principal.

## G5 a G8 · objeções incorporadas

O [parecer N4](PARECER.md), registrado em `2049d15`, revisou a extensão até `17c6deb`. O revisor conhecia os resultados. O controle é computacional, sem revisão humana independente. A [contraprova](../../../scripts/fase5_ext/revisor.py) leu parte das fontes primárias e compartilhou entradas derivadas declaradas.

1. **Transferência.** A revisão confirmou as 41 entradas das colônias, 34 missense da S2 e as 800 previsões, sem evidência de mistura de posições. A dimensão biológica da independência é limitada pelo mesmo laboratório, seleção e denominadores. Uma única troca com tráfego baixo na reserva impede conclusões fortes nesse extremo.
2. **Influência.** Omitir FCCP inverte a ordem dos erros médios em Arr3. Em G8, combinar a seleção glial alternativa e a omissão de um organoide permite ambos os sinais. Os dois diagnósticos, posteriores, estão agora no início dos respectivos relatórios.
3. **Generalização.** A segunda leitura confirmou 48 contrastes pareados do EPR e os limites de sobreposição em PIONEER. A interpretação não separa etiologia e doador onde o desenho os confunde, não extrapola a atividade enzimática do sangue para a retina e não identifica correlação clínica entre tarefas.
4. **Reprodução.** A execução integral em cópia limpa do commit `acb0b21` refez os derivados sem diferença, incluindo o PDF, o painel e as três figuras. O registro identifica a revisão testada. A documentação de encerramento e seus hashes são acrescentados separadamente. [Comandos](REPRODUZIR.md).

As decisões de validação em cada domínio estão no [relatório de continuidade](RELATORIO_FINAL.md). Falhar numa previsão é resultado científico. Bloqueio de dados significa que o teste correspondente ainda não foi executado.
