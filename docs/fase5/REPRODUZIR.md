# Reproduzir a Fase 5

Usar a raiz de um clone da branch `fase5/validacao-funcional`. A edição analítica com painel, PDF e verificador está em `9a044b25d9b7fd6c95d223eb6651d98000fde3a5`. Os documentos de fechamento e os logs posteriores não alteram os cálculos. O [manifesto de integridade](../../manifests/fase5/integridade.csv) permite conferir os bytes em uma cópia sem Git. Para testes de diferenças e de ancestralidade, usar um clone com histórico.

## Conferência rápida sem baixar matrizes

Python 3.12.14, asserções habilitadas. Os dois verificadores abaixo usam apenas a biblioteca padrão. O painel funciona localmente sem conexão. Abra **Fase 5**, escolha objetivo e estudo e expanda o inventário para filtrar as perguntas por estado.

```sh
python3 scripts/fase4/verificar.py
python3 scripts/fase5/verificar.py
```

Para os testes de cálculo, criar um ambiente separado fora do clone. O ambiente geral de edições anteriores usa outra versão de h5py. Nesta edição validamos 3.15.1. Para a leitura de tabelas PDF são necessários pdftotext e pdfimages do Poppler (25.03.0 na execução). O resumo usa DejaVu Sans regular e negrito de /usr/share/fonts/truetype/dejavu. O [log](../../manifests/fase5/logs/reexecucao.txt) inclui o ambiente instalado.

```sh
python3 -m venv ../rp5-env
source ../rp5-env/bin/activate
python3 -m pip install --only-binary=:all: -r scripts/fase5/requirements.txt
python3 -m pip check
python3 -m unittest discover -s tests/fase4 -v
python3 -m unittest discover -s tests/fase5 -v
```

## Recalcular com dados públicos

O [executor](../../scripts/fase5/reproduzir.sh) fixa uma thread OpenBLAS, semente de hash 1 e backend Agg. Examinar as licenças do [catálogo](FONTES.csv) e reservar espaço local antes do modo de obtenção. Cerca de 2,7 GB de arquivos numéricos comprimidos ou nativos, além do ambiente e de temporários. O RDS sozinho tem 1.480.039.867 bytes. Não há download de FASTQ, do Dryad completo nem de dados de participantes RUSH2A. Não incluir caches no Git. Os arquivos somente de consulta documental não são necessários para recalcular.

```sh
# Escolher uma execução. A primeira recupera entradas públicas ausentes.
bash -x scripts/fase5/reproduzir.sh --obter
# Ou reutilizar caches já populados e verificados.
bash -x scripts/fase5/reproduzir.sh
python3 scripts/fase5/verificar.py
git diff --exit-code --stat
```

O modo sem opção requer os caches de IDUA, Lee, Li e metabolismo. As rotinas anteriores de RHO e PRPF31 podem consultar fornecedores se faltar um arquivo, inclusive nesse modo. Para uso estritamente offline, limitar-se à conferência rápida ou preencher os caches antes de desligar a rede. O modo de recuperação pode falhar se o fornecedor mudar o formato, a licença ou o conteúdo. Usar a edição exata identificada pelo SHA-256. Conservar diferenças em nova revisão com avaliação de impacto. A reexecução limpa usou dados previamente recuperados, sem repetir downloads volumosos.

| Entradas e diretório padrão, relativo à raiz | Verificação e produtos |
|---|---|
| RHO em `../rhocache` | [Manifesto anterior](../../padroes-matematicos/proteinas/) e [referência](../../atlas-mutacional/uniprot.csv) P08100 v250. S1 Manian, McKee e Roushar. [Tabelas e figura](../../resultados/fase5/rho/) |
| IDUA em `../scratch/fase5/atlas` ou IDUA_CACHE | [Sete H5AD](../../expressao-genica/matrizes.csv), piloto macula0 e leitura esparsa por arquivo. [Agregados e curadoria](../../resultados/fase5/idua/) |
| Lee e Li em `../scratch/fase5/glia` ou GLIA_CACHE | [Entradas](../../manifests/fase5/glia_entradas.csv), [unidades de RPGR](../../manifests/fase5/glia_rpgr_unidades.csv). Nove matrizes, planilha de Lee e RDS Figshare v5. Leitor XDR específico para esse arquivo, com piloto de prefixo e 1.000 células |
| PRPF31 em `../scratch/rna` ou RNA_CACHE, RP_CACHE_ROOT aponta para `../scratch` | Quatro pools GSE307923. Os contrastes deduplicados RDH12 vêm da edição anterior. [Glia e organoides](../../resultados/fase5/glia/) |
| Energia em `../scratch/fase5/metab` ou METAB_CACHE | [Fontes](../../manifests/fase5/metab_fontes.csv), [coordenadas de leitura](../../manifests/fase5/metab_leituras.csv) e [Xue](../../manifests/fase5/metab_xue.csv). woeg.pdf, feng.zip e xue4.jpg. [Saídas](../../resultados/fase5/metabolismo/) |
| Revisão de artigos, suplementos e termos | Curadoria documentada, sem distribuição do conteúdo integral. [Onze domínios](../../resultados/fase5/clinica/matriz.csv), [variantes de IDUA](../../resultados/fase5/idua/variantes.csv) e [função](../../resultados/fase5/rho/funcoes.csv). A integração numérica não repete a leitura crítica dos documentos |

Os caminhos absolutos no catálogo descrevem o ambiente da consulta. A coluna URL identifica a origem. Os 168 registros de fontes são a concatenação por ordem de nome dos quatro arquivos `*_fontes.csv` em [manifests/fase5](../../manifests/fase5/). Existem 157 URLs distintas. Seis consultas de resumos complementares em glia não têm cópia local ou hash. Não contar URLs ou versões de artigo como replicações.

## Decisões numéricas e controles

- [RHO](PROTOCOLOS/RHO.md) usa 10.000 reamostragens emparelhadas por posição, PCG64 4701, e 2.000 com reajuste, semente 5105. O leitor alternativo confere tabelas publicadas e números arredondados com tolerância absoluta de 5,1 × 10⁻¹⁰.
- [Metabolismo](PROTOCOLOS/METABOLISMO.md) reutiliza 256 sorteios da Fase 4, PCG64 20261224. Razões de Feng usam 10.000 reamostragens condicionais, PCG64 52026. Nas leituras gráficas a faixa de ±2 pixels representa resolução de leitura.
- [IDUA](PROTOCOLOS/IDUA.md) e [glia](PROTOCOLOS/GLIA_RNA.md) usam somas e contrastes determinísticos. Os testes sintéticos de limites, valores ausentes e duplicidades verificam comportamento do código. Não geram evidência clínica.
- Os CSV e PNG gerados foram comparados byte a byte no ambiente fixado. Versões de bibliotecas de fontes, Poppler e BLAS e metadados de arquivos podem produzir diferenças em outros ambientes. Conferir a divergência antes de aceitar uma nova edição. A verificação de hashes não atualiza o manifesto.

## Refazer o painel e o PDF

```sh
python3 scripts/painel.py
python3 scripts/fase5/resumo.py
python3 scripts/verificar.py
python3 scripts/verificar_fase2.py
python3 scripts/verificar_fase3.py
python3 scripts/fase5/verificar.py
git diff --exit-code --stat
```

Navegação opcional em ambiente com Playwright Python 1.62.0 e Chromium no PATH (156.0.8078.79 nesta execução), via `python3 scripts/testar_painel.py`. O teste trabalha offline, proíbe solicitações de rede, percorre oito rotas e seis filtros, além das coleções e controles anteriores. [Log da verificação final](../../manifests/fase5/logs/apresentacao.txt).

O [resultado científico](RELATORIO_FINAL.md) distingue quais itens têm confirmação independente de implementação, quais têm observações experimentais externas e quais dependem de liberação. O código e os agregados são suficientes para inspecionar as decisões. Para repetir os cálculos desde as matrizes é necessária a obtenção das versões públicas indicadas.
