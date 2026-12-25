# Matrix v4 · Estudos do Cientista

**Pesquisa computacional · Sem uso clínico**

A v4 testa perguntas novas sob restrições de medição. O pesquisador pode escrever um protocolo livre ou pedir uma conjectura ao agente. A bancada só produz **F1 sintético**, com `clinical_n = 0`. O efeito estimado vale para as premissas, os instrumentos, os grupos e a janela registrados. Reproduzir um sinal embutido num modelo testa o desenho e o método de análise. A relação biológica continua por verificar.

Os [sete relatórios da v3](README.md) conservam o próprio contrato e a versão 3.0.0. **F2** designa reanálise retrospectiva. **F3** prospectivo externo e **F4** clínico permanecem bloqueados. O agente não promove evidência. Continuam valendo a transferência negativa de RHO em Scott/Manian, os intervalos que cruzam zero em YC-001 e Nmnat1, o Dataset S02 final de Chen em `BLOCKED` e RUSH2A com `clinical_n: 0`. RNA não determina fluxo metabólico. ATeam1.03 não fornece concentração absoluta de ATP. Ver [RHO](RHO.md), [energia](ENERGIA.md), [tecido](TECIDO.md) e [progressão](PROGRESSAO.md).

## Quatro estudos reproduzíveis

Cada estudo parte de quatro lotes independentes simulados, três animais por braço e lote, duas leituras técnicas por canal e instante e 1.500 reamostragens. A coluna de efeito dá intervenção menos negativo, em u.a., com IC nominal de 95%. O controle positivo e o sham são braços adicionais. Todos os custos incluem perdas e falhas.

| Relatório F1 | Hipótese primária | Efeito e IC em u.a. | Veredito |
|---|---|---|---|
| [RHO em janela delimitada](../../manifests/matrix/studies/rho-janela/report.md) | Aumento acima de 0,06 em 3 τ | +0,17383 [0,15458, 0,19630] | `CORROBORADO_IN_SILICO` |
| [Resposta glial cruzada](../../manifests/matrix/studies/glia-cruzada/report.md) | Aumento acima de 0,08 em 2 τ | +0,02325 [0,00491, 0,04150] | `REFUTADO` |
| [Energia após pulso](../../manifests/matrix/studies/energia-pulso/report.md) | Queda acima de 0,06 em 3 τ | −0,01350 [−0,03730, 0,00613] | `INCONCLUSIVO` |
| [Integridade estrutural com deriva](../../manifests/matrix/studies/estrutura-deriva/report.md) | Queda acima de 0,06 em 4 τ | Sem abertura dos grupos | `BLOQUEADO_POR_DADOS` |

**Por que refutar uma diferença positiva?** Em `glia-cruzada`, a chaperona não tem ligação causal com o marcador glial no simulador. Mesmo assim, a amostra deu IC acima de zero. O controle positivo separou-se do veículo, mas até o limite superior do contraste do teste ficou abaixo dos 0,08 u.a. registrados. Os cenários de sensibilidade também excluíram essa magnitude. A refutação vale para o efeito mínimo previsto. Esse exemplo de falso positivo ilustra o perigo de trocar a pergunta depois de olhar o resultado.

Em `energia-pulso`, três leituras primárias ficaram ausentes. A faixa com imputação extrema atravessou o limiar e a previsão de efeito constante perdeu para o nulo nos lotes omitidos. Em `estrutura-deriva`, os quatro controles de calibração reprovaram a corrida. O resultado bloqueado e o gasto permanecem no histórico.

## Executar uma investigação local

Na raiz do repositório, a CLI do Cientista usa apenas a biblioteca padrão do Python 3.12. O servidor e a verificação geral ainda usam as [dependências da v3](../../retina_matrix/requirements.txt). Use um diretório privado para cada histórico. Os exemplos usam a mesma pasta base de `serve --home`. Por padrão vale `RETINA_HOME` ou `retina_campaigns/runtime/`.

~~~sh
export RETINA_HOME="$(mktemp -d)"
python3 -m retina_matrix scientist design piloto --seed 73 \
  --model energy --factor stress --time 2 --direction decrease \
  --intensity 0.5 --margin 0.06 > "$RETINA_HOME/plano.json"
python3 -m retina_matrix scientist preregister "$RETINA_HOME/plano.json" > "$RETINA_HOME/recibo.json"
python3 -m retina_matrix scientist run piloto > "$RETINA_HOME/cego.json"
python3 -m retina_matrix scientist evaluate piloto
python3 -m retina_matrix scientist propose piloto > "$RETINA_HOME/proximo.json"
python3 -m retina_matrix scientist list
python3 -m retina_matrix scientist audit piloto
cat "$RETINA_HOME/scientist/piloto/report.md"
~~~

Com apenas `design piloto --seed 73`, o agente escolhe fator e canal por fluxos determinísticos, admite relações cruzadas e propõe uma direção inicial. Trata-se de geração combinatória de conjecturas. Originalidade na literatura e plausibilidade biológica exigem revisão humana. Edite o JSON **antes** de registrar. O campo `hypothesis` admite texto livre. O teste executável é definido por `primary` e pelo plano estatístico fixado no contrato. Confira se ambos dizem a mesma coisa.

A saída de `propose` com `protocol` preenchido pode alimentar `preregister` diretamente. O próximo estudo recebe novos animais, ID e semente. O orçamento do protocolo proposto já desconta a corrida anterior. A decisão de executar cabe ao pesquisador.

Para visualizar, inicie `python3 -m retina_matrix serve --port 3000` no mesmo ambiente e abra [Estudos do Cientista](http://127.0.0.1:3000/#cientista). O servidor aplica a autenticação da Matrix. `GET /v4/studies` separa estudos locais dos publicados, sem expor leituras nem a chave dos grupos. A Web exibe estatísticas calculadas pelo motor e exporta os resumos. O gráfico usa escala própria por estudo, com zero e margem assinalados. A interface não registra, abre ou modifica corridas. Os textos livres dos estudos locais ficam visíveis a quem tem acesso ao servidor. Não inclua identificadores pessoais.

## Desenhar do zero

[ProtocolSpec](../../retina_matrix/scientist/protocol.py) aceita um dicionário ou, pela CLI, o objeto JSON correspondente. O [contrato de dois canais](../../manifests/matrix/studies/glia-cruzada/preregistration.json) mostra o formato completo em `protocol`. Exemplo de desenho independente dos relatórios, com genótipo como único contraste e uma medição estrutural primária.

~~~python
from pathlib import Path
import os
from retina_matrix.scientist import ProtocolSpec, preregister, run_study, evaluate_study

root = Path(os.environ["RETINA_HOME"]) / "scientist"
ref = dict(name="referencia", role="negative", genotype="WT",
           chaperone=0, stress=0, glia=0, start=0, end=4)
spec = ProtocolSpec(dict(
    id="genotipo", seed=802,
    hypothesis="O índice estrutural mutante cai mais de 0,05 u.a. frente ao WT em 3 τ.",
    groups=[ref, ref | dict(name="mutante", role="treatment", genotype="mutant")],
    models=["progression", "rho"], times=[0, 1, 3],
    primary=dict(model="progression", time=3, direction="decrease", margin=0.05),
    batches=4, n_per_group=16, technical=2, bootstrap=2000,
    instrument=dict(missing=0.02, batch_sd=0.04),
    budget=dict(animals=100, credits=2800, minutes=1900),
))
print(preregister(root, spec)["sha256"])
run_study(root, "genotipo")
print(evaluate_study(root, "genotipo")["analysis"])
~~~

- Escolha um subconjunto sem repetições de `rho`, `energy`, `tissue` e `progression`. Todas as medições compartilham os mesmos indivíduos em até 16 instantes distintos e crescentes de 0 a 4 τ. Um canal e instante formam o desfecho primário. A margem positiva em u.a. precisa atingir a resolução.
- Use um `negative` e um `treatment`. Acrescente `positive` e `sham` quando aplicáveis. Cada braço declara genótipo, janela e intensidades adimensionais em [0, 1]. Um sham é uma condição simulada explícita. A configuração de seus fatores cabe ao autor.
- Registre de 3 a 20 lotes e de 6 a 200 animais **por braço ao todo**, em múltiplo do número de lotes, com pelo menos dois animais por célula. O desenho admite 1 a 10 leituras técnicas por ocasião, até 50 mil leituras por estudo e 500 a 5 mil reamostragens. O protocolo tem tamanho fixo e não repõe perdas.
- O orçamento limita simultaneamente animais, créditos e minutos operacionais simulados. Cada animal custa 5 créditos e 2 minutos. O QC por lote e canal custa 4 e 3. Cada leitura de RHO, energia, tecido ou progressão custa respectivamente 2/1, 3/2, 4/3 ou 5/4 em créditos/minutos. São hipóteses de planejamento sem cotação real. Minutos operacionais não convertem τ em tempo fisiológico.

## Como funciona a separação

O [fluxo do Cientista](../../retina_matrix/scientist/workflow.py) envia somente o desenho operacional a um [processo descartável](../../retina_matrix/bench/__main__.py). A semente da bancada deriva do SHA-256 do protocolo canônico completo, incluindo ID e semente escolhida. Mudar o contrato muda os sorteios. Há endereços distintos para alocação, animal, lote, calibração, perdas e leituras. A randomização é em blocos balanceados por lote. O processo não recebe a hipótese textual nem a regra de decisão. O Cientista recebe IDs opacos, lote, canal, instante, réplica, valor, unidade, status, QC e custo. O estado biológico fica no processo da bancada e não é persistido.

Após o QC integral, a abertura reproduz a corrida e exige o SHA-256 das leituras, controles e custo. Devolve somente o mapa de IDs para braços. A análise primária grava esse mapa em `evaluation.json`. Um QC reprovado preserva o cegamento. Uma falha posterior de tamanho amostral ou do controle positivo bloqueia a interpretação depois da abertura.

| Canal | Premissa F1 da bancada |
|---|---|
| `rho` | Transição de tráfego da v1 com basal WT ou mutante e resposta à chaperona. Sem ajuste por variante específica. |
| `energy` | Índice relativo do modelo H01/M3 da v1, com demanda elevada na janela de estresse. |
| `tissue` | Marcador da v1 em resposta à intervenção glial. Sem inferência de regeneração ou função. |
| `progression` | Decaimento exponencial sintético por genótipo e estresse. Sem dados de pacientes e sem escala de área. |

A composição permite medir canais em conjunto. O efeito individual compartilhado pode induzir correlação. O motor não estima acoplamentos causais entre canais. Para acrescentar um adaptador, declare observável e custo no [catálogo](../../retina_matrix/bench/__init__.py), implemente a resposta apenas no processo da bancada, descreva a validação externa em [design.py](../../retina_matrix/scientist/design.py) e teste o domínio, as unidades e o cegamento. Uma nova versão de código exige novo registro e preservação do histórico da versão anterior.

### Imperfeições instrumentais

O contrato expande os padrões de `instrument`. Desvios gaussianos de animal e lote são compartilhados dentro de suas unidades. O desvio do ruído técnico é `noise × (1 + |sinal|)` na escala numérica em u.a. Há deriva em u.a./τ, passo finito, limite de detecção e saturação. Dois padrões em 25% e 75% da faixa útil são medidos no início e no fim. O erro tolerado é o maior entre um passo e 5% da faixa. A falha de calibração desloca o sinal em 30% dessa faixa.

`missing` remove leituras ao acaso. `systematic_loss` remove animais inteiros do tratamento. `ausente`, `abaixo_ld` e `saturado` têm valor nulo em JSON e causas distintas. Um zero quantizado tem status `zero` e valor 0. Valores na faixa são `ok`. A censura é tratada na escala recortada do instrumento. O sinal acima do teto permanece desconhecido.

## Decisão e próximo teste

A [análise](../../retina_matrix/scientist/analysis.py) calcula a média das leituras válidas por animal, a média por braço e lote e o contraste médio com peso igual por lote. Reamostra lotes e depois animais dentro de cada braço do lote sorteado. O IC usa os percentis 2,5% e 97,5%. Com poucos lotes, a cobertura pode ser pobre. Réplicas técnicas, tempos e canais não aumentam o número de animais.

O comparador simples prevê contraste zero. O concorrente prevê a média dos contrastes dos demais lotes. Ambos são pontuados pelo erro absoluto médio ao omitir um lote por vez. As três faixas de sensibilidade avaliam omissão de lotes, propagação local de ruído técnico duplicado com quantização e imputação nos extremos instrumentais. Para ausência usam-se zero e o teto, para leituras abaixo do limite usam-se zero e LD, e para saturação usa-se o teto. As faixas são cenários separados, sem cobertura estatística conjunta.

1. Falha de QC, menos de dois animais avaliáveis por braço e lote ou controle positivo sem separação robusta do negativo bloqueiam a interpretação. O positivo verifica separação em qualquer direção.
2. Oriente os contrastes para a direção prevista. Se todo o IC e as três faixas estiverem abaixo da margem, refute a magnitude registrada.
3. Para corroborar em F1, exija todos acima da margem, ganho de erro positivo frente ao nulo e, quando presente, separação robusta do sham na direção prevista. O restante é inconclusivo.

O [seletor](../../retina_matrix/scientist/design.py) compara três previsões equiprováveis para novos lotes. São zero, a margem orientada constante e o contraste observado proporcional à intensidade relativa ou ao tempo. Considera frações de ¼, ½, ¾ e 1, sete opções de número de lotes e uma, duas ou quatro leituras técnicas. Mantém os controles e escolhe o maior tamanho balanceado viável em cada desenho. Usa somente o canal primário. A incerteza aproximada combina dispersão observada entre lotes, variação individual, ruído e resolução. A informação mútua em bits usa uma aproximação normal dividida pelos pontos médios das três previsões. O escore pondera a retenção binomial e a probabilidade configurada de falha de calibração. Não modela toda a censura, deriva ou dependência entre falhas. O máximo vale para essa grade e essas premissas. Empates favorecem menor custo em créditos.

A proposta já inclui as previsões em `rivals`. Se registrada, a próxima análise pontua as três nos lotes novos, sem mudar retroativamente o critério de decisão. Um bloqueio ou saldo insuficiente produz `protocol: null`. O orçamento é por protocolo e sucessão de propostas. Não há controle financeiro global entre diretórios.

## Auditoria externa

1. Obtenha uma revisão confiável e confira `python3 -m retina_matrix verify`. O inventário inclui código, interface, contratos, arquivos brutos F1 e relatórios. Para repetir também os sete cálculos da v3, use o [modo estrito com as fontes autorizadas](README.md#reproduzir-os-sete-relatórios).
2. Preserve o recibo original fora do diretório de trabalho **antes da coleta**. O SHA-256 de cada evento cobre o objeto sem o campo externo `sha256`, em JSON UTF-8 com chaves ordenadas, sem espaços extras e sem NaN. `previous` liga pré-registro, corrida, avaliação e proposta. O hash do arquivo no inventário cobre os bytes completos e portanto é diferente do hash do evento.
3. Confira `preregistration.json`, depois `run.json` e os padrões de QC. Reconte animais por lote e braço com a alocação liberada em `evaluation.json`. Compare o IC, controles, perdas, cenários, pontuação e saldo com `report.md` e `proposal.json`. O relatório inclui o ensaio real necessário e o critério para derrubar a previsão. Uma nova escala e margem devem ser registradas nesse ensaio.
4. Repita em ambiente idêntico. A edição usa CPython 3.12.14, Linux x86-64 e glibc 2.41. `audit` recria o estudo inteiro em diretório vazio e compara todos os arquivos byte a byte, inclusive as análises exploratórias. O comando não modifica os originais.

~~~sh
python3 -m retina_matrix scientist list --published
python3 -m retina_matrix scientist audit glia-cruzada --published \
  --expected 6f659c0d31401732c83c015371960d21a961e739a4042c82b8623fe7e596442e
for id in rho-janela energia-pulso estrutura-deriva; do
  python3 -m retina_matrix scientist audit "$id" --published
done
~~~

**Análises fora do plano.** Após avaliar `piloto`, a alteração abaixo usa as mesmas observações no instante basal. O motor sela uma emenda ligada à avaliação original antes do recálculo. A saída e o relatório em `explore-<hash>/` recebem automaticamente a classificação `EXPLORATÓRIA`. A primária e a proposta permanecem intactas. Um novo desenho ou coleta requer outro ID.

~~~sh
cat > "$RETINA_HOME/basal.json" <<'JSON'
{
  "hypothesis": "O índice energético já difere no basal em mais de 0,06 u.a.",
  "primary": {"model": "energy", "time": 0, "direction": "decrease", "margin": 0.06}
}
JSON
python3 -m retina_matrix scientist evaluate piloto --explore "$RETINA_HOME/basal.json"
python3 -m retina_matrix scientist audit piloto
~~~

**Limite de custódia.** O isolamento é entre processos e interfaces. O proprietário da máquina com código e semente pode reproduzir o mecanismo. Um SHA-256 local não prova autoria, data, cegamento perante o administrador ou ausência de estudos omitidos. As gravações exclusivas impedem substituição pela API e o replay detecta divergências. Contra reescrita ou remoção do histórico inteiro, mantenha a cópia e os hashes com custodiante independente. Para validação de dados externos, siga a [custódia separada da v3](VALIDACAO.md).
