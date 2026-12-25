# Reprodução da edição 1 · 25 de dezembro de 2026

Base `6b3f94ef48d62f6d7746a49dea36121e54333ad5`. O [inventário](../../manifests/origins/entradas.json) registra versões, URLs, transformação, direitos, hashes dos oito originais externos conferidos e dos derivados locais. [Fontes bibliográficas](../../manifests/origins/fontes.csv) · [auditoria](AUDITORIA.md). O hash comprova identidade dos bytes perante uma edição confiável. Não comprova anterioridade perante o administrador.

## Repetir sem rede de dados

Na raiz, em CPython 3.12.14 no Linux x86-64 com glibc 2.41, instalar as dependências já usadas na Matrix. Para as seis suítes históricas, acrescentar os requisitos das fases e do Lab. A v4 usa a biblioteca padrão. Nenhuma fonte clínica é necessária.

~~~sh
python3 -m venv ../origins-env
. ../origins-env/bin/activate
python3 -m pip install --only-binary=:all: -r retina_matrix/requirements.txt -r scripts/fase5/requirements.txt -r retina_lab/requirements.txt
export OPENBLAS_NUM_THREADS=1
python3 -m retina_origins verify
python3 -m retina_origins registry > ../registro-origins.json
python3 -m retina_origins panel | cmp - manifests/origins/painel.json
python3 -m retina_origins run | cmp - manifests/origins/resultados.json
python3 -m unittest discover -s tests/origins -v
python3 -m retina_lab verify
python3 -m retina_matrix verify
~~~

`registry` converte as quatro tabelas Markdown em JSON com perguntas, arestas, hipóteses, métodos, resultados, negativos e lacunas. As chaves de fonte são PMID. `panel` é a projeção para a Web. `run` confere as entradas, executa F2 e só depois F1, incluindo registro em pasta temporária, bancada em outro processo, QC, abertura, decisão, proposta e replay byte a byte. A própria v4 retém cegamento se o QC falhar. Não se sobrescreve o catálogo. `verify` exige ainda a identidade do inventário Matrix, do painel e da saída numérica. Não atualizar hashes para contornar divergência.

O [JSON de resultados](../../manifests/origins/resultados.json) usa dez casas decimais como limite de serialização para ruído de ponto flutuante. Isso não representa precisão instrumental. A saída identifica o código por SHA-256, a base Git pelo manifesto, a semente de reamostragem nos [protocolos](PROTOCOLOS.md) e a da bancada no [contrato](../../manifests/origins/controle.json). Os ganhos de P1 usam MAE em razão WT. P2 compara PRCD/α-tubulina. P3 tem chaves de idade em semanas, µV e µm. P4 dá pmol/µg por segundo de coleta indicado, sem divisão pelo tempo. P5 conserva percentuais da ONL, EPM e denominadores no [CSV](../../manifests/origins/picos.csv) e diferenças em pontos percentuais na saída. Unidades F1 são arbitrárias, sem participantes. O cenário de arredondamento de P5 e a faixa Bonferroni de P3 vieram depois da revisão.

Para inspecionar a trajetória reduzida, use `design.trajectory` como abaixo. As sensibilidades são as da disfunção em relação aos ganhos direto e mediado. O arquivo de configuração fixa as entradas exógenas por perfil e tempo. A bancada da Matrix é um controle separado.

~~~sh
python3 - <<'PY'
from retina_origins import DATA, design
import json
spec = json.loads((DATA / 'desenho.json').read_bytes())
for row in design.trajectory(spec, "G1", 0, .5, clamp=True):
    print(row)
PY
~~~

Para conservar os cinco artefatos do controle F1 localmente use uma pasta privada vazia.

~~~sh
export RETINA_HOME="$(mktemp -d)"
python3 -m retina_matrix scientist preregister manifests/origins/controle.json
python3 -m retina_matrix scientist run origens-controle > "$RETINA_HOME/cego.json"
python3 -m retina_matrix scientist evaluate origens-controle
python3 -m retina_matrix scientist audit origens-controle --expected 976cd098a8acb46fefe1ae90722964de93d757e6d96c9f008e898e645a38e30a
~~~

Para consultar a seção de leitura, execute `python3 -m retina_matrix serve --host 127.0.0.1 --port 3000` e acesse [#origens](http://127.0.0.1:3000/#origens). O servidor segue a autorização da Matrix, verifica os bytes antes de servir `GET /v4/origins` e não entrega identificadores ou arquivos externos nesse endpoint.

## Auditoria opcional dos dados primários

Esta etapa usa rede pública. Deixe as fontes fora do repositório. Abrir a partir das URLs fixadas, sem credenciais ou compras. Os dois XLSX novos são suficientes para reproduzir [medidas.json](../../manifests/origins/medidas.json). Somente a extração opcional usa openpyxl 3.1.5.

~~~sh
python3 -m pip install openpyxl==3.1.5
export ORIGINS_CACHE="$(mktemp -d)"
python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import json, os
sources = json.loads(Path("manifests/origins/entradas.json").read_bytes())["sources"]
for name in ("caruso.xlsx", "megaw.xlsx"):
    meta = sources[name]
    with urlopen(meta["url"], timeout=90) as response:
        blob = response.read()
    if sha256(blob).hexdigest() != meta["sha256"]:
        raise ValueError(name)
    (Path(os.environ["ORIGINS_CACHE"]) / name).write_bytes(blob)
PY
python3 -m retina_origins.extract "$ORIGINS_CACHE" | cmp - manifests/origins/medidas.json
~~~

- **Scott e Manian.** No XLSX v1, comparar D–H das linhas missense indicadas por `linha` em [rho_s2.csv](../../manifests/fase5_ext/rho_s2.csv). No arquivo de Manian, unir por `protein`, conferir `composite_score` a nove casas contra T em [pares.csv](../../resultados/fase5_ext/rho/pares.csv). Só o painel dirigido fornece o novo alvo. As leituras em colônias, a tese e os derivados históricos servem à auditoria de transferência. [Histórico de direitos](../../manifests/fase5_ext/rho_clinica_fontes.csv) e [superfície](../../manifests/fase5/rho_idua_fontes.csv).
- **Megaw.** Folha Fig 3, razão publicada na coluna D. B/C a partir das intensidades impressas difere até 0,000000197 da razão. O extrator verifica a volta de B/D a C na precisão da coluna C, 0,01. Não altera o valor publicado em D. A [ficha estrutural](ESTRUTURA.md) dá as demais conferências e os limites de n.
- **Caruso.** Folha Figure 1, linhas 5–7 e 21–23, colunas S–Z e AC–AJ sem células vazias. Médias de ONL das colunas com 12 distâncias fora do nervo óptico, blocos iniciados nas linhas 5, 23 e 41. Figure 4, linhas 20–22 e 34–36, pares média e STDV nas colunas B–I. Em [medidas.json](../../manifests/origins/medidas.json) o primeiro braço é controle, o segundo é o mutante com ablação. No bloco PRCD a referência é WT.
- **Arango-Gonzalez.** Conferir o TIFF S2 pelo hash. Ler as linhas TUNEL, cGMP e Calpain na metade Mutants, somente colunas Mean, SEM e n por modelo, sem usar a razão normalizada por TUNEL. A transcrição foi conferida por inspeção independente. O replay usa o CSV conferido, sem OCR. [Interpretação e divergências](CONES_TRANSICAO.md).

Os dados novos são adaptações com recorte, tradução de rótulos e agregação das tabelas de Megaw et al., Caruso et al. e Arango-Gonzalez et al. sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). As tabelas mantêm a atribuição e os termos dos autores originais. Textos e figuras de terceiros não foram republicados. [NOTICE](../../NOTICE) e licenças do projeto preservados.
