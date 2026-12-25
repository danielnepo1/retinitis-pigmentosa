# Matrix 3.0 · Custódia e validação de uma reserva

Uma reserva é um conjunto de desfechos mantido fora do desenvolvimento até o registro das previsões. O [avaliador](../../retina_matrix/validation.py) roda pela linha de comando, separado da interface web. O processo começa com um protocolo e termina com uma decisão para o domínio declarado. Uma aprovação não incorpora código ao laboratório nem autoriza uso clínico.

## Responsabilidades antes da abertura

1. **Custodiante.** Verifique permissão, proveniência, escala, instrumento, população e identidade das unidades independentes. Atribua identificadores pseudônimos estáveis. Mantenha juntos os dois olhos, as visitas e os cortes da mesma pessoa quando a unidade for a pessoa. Separe treino, calibração e teste antes de qualquer ajuste. Faça o mesmo para os lotes ou centros quando essa independência fizer parte da pergunta científica.
2. **Equipe do modelo.** Defina antes do teste o desfecho, o comparador, a repetibilidade, o tamanho amostral, os limites e quando se abster. Use treino para ajustar e calibração para construir intervalos preditivos de 90%. Entregue ao custodiante o plano com previsões e referências para todas as amostras de teste, sem desfechos. Mantenha o agente pesquisador sem acesso à reserva e ao banco.
3. **Custodiante.** Gere o compromisso com `commitment` em ambiente privado. Complete o plano com o hash, confira os demais artefatos, execute `freeze` e arquive externamente o plano e seu identificador. Use `score` uma vez. Registre inclusive resultados negativos e abstenções. Novos ajustes exigem outra reserva independente.
4. **Revisores.** Uma pessoa verifica os métodos e outra decide sobre a aplicação no domínio. Ambas precisam de contas Unix distintas da conta que executou `freeze` e entre si. A rejeição pode ocorrer diretamente após a avaliação ou depois do parecer técnico.

## Contrato dos dois JSONs

Use objetos JSON em UTF-8, com nomes de campos únicos e exatamente os campos do exemplo. Textos obrigatórios têm de 1 a 500 caracteres, sem espaços nas pontas. Use números finitos. Não inclua nomes, prontuários, caminhos pessoais, código ou estados internos do simulador.

| Campo | Conteúdo |
|---|---|
| `study`, `domain`, `instrument`, `endpoint`, `unit` | Iguais em ambos os arquivos. Escolha uma unidade de medida por reserva. |
| `scope` | `synthetic` para simulação, `retrospective` para reanálise, `internal` para reserva interna ou `external` para reserva externa independente. Os dois primeiros nunca são elegíveis. |
| `permission`, `protocol`, `repeatability` | Referência à autorização, versão do protocolo e evidência de repetibilidade que justifica a tolerância. A verificação documental cabe aos revisores. |
| `source_hash`, `model_hash` | SHA-256 em 64 caracteres hexadecimais minúsculos do acervo reservado e do artefato congelado do modelo. Preserve os arquivos e o procedimento de cálculo. A CLI verifica o formato desses campos. |
| `target_hash` | Valor de `commitment` para as observações da reserva. A ordem das linhas e o nome do estudo não participam desse hash. Preserve os tipos e valores originais, inclusive a distinção entre `1` e `1.0`. |
| `train`, `calibration` | Listas não vazias de identificadores únicos de unidades independentes. Os grupos de teste vêm de `predictions`. As três partições devem ser disjuntas. |
| `predictions` | Uma linha por `sample` única, com `group`, previsão do comparador em `reference`, `low ≤ prediction ≤ high` e `reason` vazio. Para abstenção, use `null` em `prediction`, `low` e `high`, informe `reason` e mantenha a referência numérica. |
| `observations` | Exclusivo do arquivo privado. Uma linha com `sample`, `group` e `value` por previsão, inclusive para abstenções. Nenhuma amostra pode faltar, sobrar ou mudar de grupo. |

## Ensaio reproduzível com dados sintéticos

Na raiz do projeto, em Bash com as dependências instaladas, execute os blocos em sequência na mesma sessão. A demonstração gera ambos os arquivos na mesma pasta privada para facilitar a inspeção. Em produção, somente o custodiante vê o arquivo de desfechos. Os limites e as medidas abaixo são artificiais.

~~~bash
umask 077
D=$(mktemp -d /tmp/matrix-synthetic.XXXXXXXX)
export D
DB="$D/reservas.sqlite"
python - <<'PY'
import hashlib
import json
import os
from pathlib import Path

d = Path(os.environ["D"])
def save(name, obj):
    data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
    (d / name).write_bytes(data)
    return hashlib.sha256(data).hexdigest()

common = dict(study="demo-01", domain="bancada simulada",
              instrument="leitor virtual", endpoint="sinal", unit="u.a.")
predictions, observations = [], []
for i in range(7):
    for j in range(10):
        key = dict(sample=f"s{i}.{j}", group=f"u{i}")
        predictions.append(dict(**key, reference=0, prediction=1,
                                low=0.9, high=1.1, reason=""))
        observations.append(dict(**key, value=1 if j else 1.15))

source = save("alvos.json", dict(**common, observations=observations))
model = save("modelo.json", dict(constant=1, radius=0.1))
save("rascunho.json", dict(
    **common, scope="synthetic", permission="demonstração sintética",
    protocol="demo-v1", repeatability="valor artificial para o teste",
    source_hash=source, model_hash=model,
    train=["A", "B"], calibration=["C", "D"], predictions=predictions,
    limits=dict(min_groups=5, gain=0.3, mae=0.2, width=0.4,
                coverage=0.05, abstain=0.05)))
PY
~~~

O custodiante calcula o compromisso e o inclui antes da selagem. O comando `commitment` calcula o hash das observações ordenadas por `sample`. A conferência da correspondência com o plano ocorre em `score`.

~~~bash
python -m retina_matrix commitment "$D/alvos.json" > "$D/compromisso.json"
python - <<'PY'
import json
import os
from pathlib import Path

d = Path(os.environ["D"])
plan = json.loads((d / "rascunho.json").read_bytes())
plan.update(json.loads((d / "compromisso.json").read_bytes()))
(d / "plano.json").write_text(json.dumps(plan), encoding="utf-8")
PY
python -m retina_matrix freeze "$DB" "$D/plano.json" > "$D/selo.json"
ID=$(python -c 'import json,sys; print(json.load(sys.stdin)["id"])' < "$D/selo.json")
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix score "$DB" "$ID" "$D/alvos.json"
python -m retina_matrix audit "$DB" "$ID"
~~~

O primeiro estado é `SELADO`. A pontuação deve mostrar 70 amostras em sete grupos, MAE de 0,015, ganho de 1, cobertura de 90% e nenhuma abstenção. Apesar de satisfazer os limites artificiais, a reserva termina em `NÃO LIBERADO` por ser sintética. O próximo bloco verifica que o próprio autor não pode registrar o parecer.

~~~bash
if python -m retina_matrix review "$DB" "$ID" technical --note "Teste de independência"
then
    echo "Falha inesperada no controle de autoria"
else
    echo "Confira a mensagem de exigência de parecer independente"
fi
python -m retina_matrix audit "$DB" "$ID"
~~~

### Revisão de uma reserva real

Cada revisor usa o caminho autorizado em `DB` e o identificador arquivado em `ID` na própria sessão. Os comandos abaixo ilustram decisões condicionadas à análise efetiva de uma reserva real elegível. Use uma justificativa específica e sem dados pessoais. Não altere o escopo da demonstração para testar uma aprovação.

~~~bash
# Primeiro revisor
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix review "$DB" "$ID" technical --note "$PARECER_TECNICO"

# Segundo revisor, em outra conta, após conferência do parecer
python -m retina_matrix audit "$DB" "$ID"
python -m retina_matrix review "$DB" "$ID" approve --note "$JUSTIFICATIVA"
python -m retina_matrix audit "$DB" "$ID"
~~~

Se a evidência for insuficiente, a alternativa antes da decisão final é `python -m retina_matrix review "$DB" "$ID" reject --note "$MOTIVO"`. A decisão encerra a reserva. O teste automatizado de ordem, autoria e integridade usa identificadores simulados em banco temporário e pode ser repetido com `python -m unittest discover -s tests/matrix -p test_validation.py -v`.

## Leitura dos critérios

As médias são calculadas primeiro dentro do grupo e depois entre grupos com pesos iguais. A pontuação exige ao menos dois grupos com previsão. MAE, RMSE, viés, ganho, cobertura e largura são condicionais às previsões emitidas. Viés positivo indica observação maior que previsão. A taxa de abstenção inclui também grupos inteiramente recusados. O campo `abstained` conta medidas recusadas. `mean_group_p95` é a média dos percentis 95 de erro absoluto dentro de cada grupo com previsão. `worst_absolute` registra o pior erro entre todas as medidas previstas. Inspecione `groups`, `total_groups` e as razões antes de interpretar a precisão.

Os intervalos percentis nominais de 95% usam 2.000 reamostragens pareadas de grupos com semente 3001 e previsões fixas. O campo `ci95.rmse` dá o intervalo na unidade do desfecho e `ci95.mse` usa a unidade ao quadrado. A cobertura mede a fração de observações dentro de seus intervalos por grupo, depois a média dessas frações. Ela não garante cobertura simultânea de uma trajetória completa. A incerteza do reajuste do modelo e a dependência entre grupos exigem análises adicionais.

| Campo de `limits` | Condição de passagem |
|---|---|
| `min_groups` | Número de grupos com previsão pelo menos igual ao mínimo inteiro, que deve ser ≥ 2. |
| `gain` | Limite inferior do IC do ganho em MAE, referência menos modelo, estritamente maior que o ganho mínimo ≥ 0. |
| `mae` | Limite superior do IC do MAE estritamente abaixo do teto positivo. |
| `width` | Limite superior do IC da largura média menor ou igual ao teto positivo. |
| `coverage` | Todo o IC de cobertura dentro de 0,90 ± tolerância. A tolerância vai de 0 a 0,10. |
| `abstain` | Abstenção média observada menor ou igual ao máximo, no intervalo de 0 inclusive a 1 exclusivo. |

Use a unidade do desfecho para ganho, erro e largura. Cobertura e abstenção são frações. Todos os critérios devem passar para iniciar revisão técnica em escopo interno ou externo. Uma aprovação interna continua restrita ao domínio interno. O mínimo computacional de dois grupos não justifica o tamanho amostral de um estudo.

## Limites de segurança e rastreabilidade

- Use uma pasta privada fora da aplicação, da pasta pública e do repositório. O banco é criado com modo `0600`. A revisão por contas diferentes exige controle de acesso administrado ao banco e à pasta em que o SQLite cria arquivos transacionais. Até `audit` abre uma transação de escrita. Mantenha os desfechos em diretório separado, exclusivo do custodiante. Evite credenciais e informações pessoais nos argumentos, notas, históricos e logs.
- O banco guarda o plano completo, metadados, identificadores, resultados agregados e pareceres. O arquivo de desfechos permanece sob custódia externa. Um hash não anonimiza dados. Conserve também o compromisso em acesso restrito.
- Dentro do mesmo banco, o sistema bloqueia repetição de estudo, fonte ou compromisso dos alvos, e uma segunda pontuação bem-sucedida. Ele não detecta todas as sobreposições parciais entre acervos, identificadores trocados, restaurações ou bancos paralelos. Cabe ao custodiante manter um registro único e verificar essas situações.
- O identificador da reserva inclui a versão da Matrix e o plano. Arquive a revisão exata do software, dependências, protocolo, autorização, identificador, `score_hash` e pareceres em registro externo com controle de alterações. Os hashes locais detectam inconsistências, mas quem controla o armazenamento pode reescrever o histórico. A identidade Unix distingue contas e depende de sua administração. Não há assinatura digital, criptografia automática do banco ou verificação automática de independência científica.
