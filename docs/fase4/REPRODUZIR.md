# Reprodução da Fase 4

Na raiz de uma cópia limpa da branch, usar Python 3.12.14 com asserções habilitadas e pdftotext do Poppler (25.03.0 na execução). Os [requisitos](../../scripts/fase4/requirements.txt) fixam o ambiente do cálculo novo. Para os geradores antigos de PDF e painel, consultar [validação da Fase 3](../../validacao/fase3.md). Não é preciso baixar dados clínicos.

## Conferência offline

Com as bibliotecas instaladas, estes comandos conferem a edição publicada sem consultar os fornecedores. A checagem de integridade isolada só usa a biblioteca padrão.

```sh
python3 scripts/fase4/verificar.py
python3 scripts/fase4/auditar_base.py
python3 -m unittest discover -s tests/fase4 -v
```

## Reexecução analítica

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --only-binary=:all: -r scripts/fase4/requirements.txt
bash -x scripts/fase4/reproduzir.sh
git diff --exit-code
```

O [executor](../../scripts/fase4/reproduzir.sh) mostra cada comando e para no primeiro erro. Primeiro confere a edição congelada. Regrava tabelas e figuras de Fase 4 e compara SHA-256 ao final. Para rodar um eixo, usar os mesmos comandos de sua seção no executor. O rascunho de acesso e a extração da literatura são curadoria manual. A execução computacional não refaz a triagem humana nem valida direitos ou resultados clínicos.

* RHO reutiliza `../rhocache`, inclusive P08100.json. O programa histórico verifica as nove entradas de [fontes.tsv](../../padroes-matematicos/proteinas/fontes.tsv). Quando o cache está vazio, os geradores consultam as fontes públicas. O consumo local observado de RHO foi cerca de 10 MB. Uma versão diferente da referência interrompe a execução.
* RNA usa `RNA_CACHE` (padrão `../scratch/rna`) e `RP_CACHE_ROOT` (pasta superior do cache de RNA) para reaproveitar redescache e fase2cache/geo. Piloto de uma matriz antes das quatro, total de entradas públicas de RNA da ordem de 150 MB. Os arquivos esperados estão em [rna_sha256.csv](../../manifests/fase4/rna_sha256.csv). Mudanças de metadados dinâmicos podem bloquear nova coleta. Recuperar a versão congelada, sem trocar hashes para fazer passar um teste. Nunca colocar os caches no Git.
* A execução limpa em worktree separado reutilizou apenas caches de entradas conferidas. Ambiente virtual novo, uma thread OpenBLAS, PYTHONHASHSEED=1, Matplotlib Agg. Não foram necessários serviços pagos. [Instalação](../../manifests/fase4/logs/pip.txt) · [Saída da execução](../../manifests/fase4/logs/limpa.txt) · [Executor completo](../../manifests/fase4/logs/integrada.txt).
* [Integridade](../../manifests/fase4/integridade.csv) cobre scripts, protocolos, testes, manifests e resultados. A comparação desta edição exige identidade de bytes. A segunda implementação por SVD aceita diferença absoluta até 10⁻⁸ nos resultados arredondados. A comparação RNA com a tabela histórica de cinco casas permite 5,01 × 10⁻⁶. Plataformas, bibliotecas de álgebra linear e fontes gráficas distintas podem produzir diferenças de bytes. Registrar e revisar tais diferenças antes de concluir reprodução. Não recalcular nem substituir automaticamente o manifesto.
* Para comparar duas cópias dos resultados de RNA, há a opção `python3 scripts/fase4/rna_report.py --compare-root CAMINHO_DA_COPIA`. É uma verificação adicional sobre as saídas completas. A [comparação registrada](../../resultados/fase4/rna/reproducibilidade.csv) cobre 28 produtos.

## Rastreabilidade

Os 30 comandos de [reprodução histórica](../../manifests/fase4/logs/base.txt) ocorreram em 23294062f00d866585d77c7fdd13ec27471844ac. O log guarda código de saída e últimas linhas. Os geradores de PDF só foram executados nesse worktree. O primeiro cálculo de RHO está em c862c89, após protocolo 5df88c4. A extensão foi especificada em 6836426 e implementada em 8b37776. A revisão e0b0fa1dc5cd5be12c2ac491b738a828ec0d4e21 contém os cálculos de quatro eixos, incluindo o contrato sintético. A revisão be0c53d7841e557f29ea60c561fe3edf88563350 inclui o executor, verificação, auditoria computacional e a matriz clínica de oito estudos. Os primeiros protocolos de RNA, metabolismo e RUSH2A estão em 581dac3. Cada emenda está identificada no documento ou em arquivo adicional.

O [catálogo de fontes](FONTES.csv) dá autoria, versão, acesso, localização, transformação e uso. Registros incluem versões de uma mesma fonte. Caminhos externos ou de cache identificam o arquivo analisado no computador de origem, sem garantia de permanência. Os hashes das extrações documentais referem-se ao arquivo indicado, que pode ser uma síntese de metadados, e não ao conteúdo da publicação. As entradas de dados para cada ajuste estão nos manifests por eixo e as do inventário estão em [base.json](../../manifests/fase4/base.json). As sementes de RHO foram 4701 e 4711, a do contrato sintético foi 4702 e a dos cenários foi 20261224. Não há sorteio na análise de RNA.
