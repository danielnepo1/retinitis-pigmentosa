# Como conferir e reproduzir a continuidade da Fase 5

[Protocolo de cada eixo](PROTOCOLOS/) · [Código](../../../scripts/fase5_ext/) · [Testes](../../../tests/fase5_ext/) · [Saídas](../../../resultados/fase5_ext/) · [Ambiente exato](../../../manifests/fase5_ext/ambiente.txt) · [SHA-256](../../../manifests/fase5_ext/integridade.csv) · [Execução em cópia limpa](../../../manifests/fase5_ext/execucao.txt)

Trabalhe na raiz de uma cópia limpa desta revisão. Para revisão documental e do painel bastam os arquivos do repositório. Os geradores reescrevem derivados, por isso o executor primeiro confere os hashes da distribuição. Nenhum modo atualiza o manifesto de referência. Scripts com asserções requerem Python sem otimização. Não execute com `-O`.

## Conferência sem rede e sem dados externos

A primeira sequência usa só a biblioteca padrão de Python 3.12. Confere as três edições, arquivos, vínculos internos da continuidade e denominadores. Não reestima os resultados.

~~~sh
python3 scripts/fase4/verificar.py
python3 scripts/fase5/verificar.py
python3 scripts/fase5_ext/verificar.py
~~~

Para as suítes, instale uma vez o [ambiente fixado](../../../scripts/fase5/requirements.txt). A instalação das dependências requer acesso aos pacotes ou um espelho local. Use Python 3.12 em Linux. A rotina rápida executa 33 testes da Fase 4, 24 da primeira edição da Fase 5, 33 da extensão e a revisão numérica usando os derivados versionados.

~~~sh
python3 -m venv ../rp5-env
../rp5-env/bin/python -m pip install -r scripts/fase5/requirements.txt
bash scripts/fase5_ext/reproduzir.sh --rapido
~~~

## Reexecução completa da extensão

Reserve 6 GiB de memória útil e 2 GB de disco livre além do ambiente. No Linux de referência há Poppler com `pdftotext` e fontes DejaVu em `/usr/share/fonts/truetype/dejavu/`. Os caches padrão são pastas irmãs do clone. Use esses caminhos para a auditoria independente e evite redefinir `RNA_EXT_CACHE` e `ENERGIA_CACHE`. A primeira opção abaixo obtém apenas as entradas públicas ausentes. A segunda exige os mesmos arquivos em cache e opera sem rede. Escolha uma opção por execução.

~~~sh
bash scripts/fase5_ext/reproduzir.sh --obter
bash scripts/fase5_ext/reproduzir.sh --cache
git diff --exit-code HEAD --stat
git status --porcelain
~~~

O [executor](../../../scripts/fase5_ext/reproduzir.sh) limita as bibliotecas numéricas a uma linha de execução, usa as sementes dos protocolos e verifica os arquivos ao final. Se o provedor mudar a versão, interrompa a comparação exata, guarde os dois hashes e reveja a mudança. Um arquivo compactado pode ter hash novo mesmo com membros idênticos. A rotina de Hirami confere o pacote e cada PDF. A revisão no ambiente de referência usa o pacote v1 original. Fontes, Poppler, versões numéricas ou renderizadores diferentes podem alterar bytes de gráficos e PDF. Não sobrescrever hashes para apagar uma diferença.

| Origem e transformação | Entradas fixadas fora do clone | Saída auditável e limite |
|---|---|---|
| Atlas e RHO histórica | [Manian e Roushar](../../../padroes-matematicos/proteinas/fontes.tsv), dois CSV em `../rhocache` | Recontagem da base, 480 pares principais e reajuste em cinco recortes. Não refaz ClinVar, gnomAD, PRPF31 ou o RDS RPGR. |
| [RHO](RHO.md) | `../scratch/rho`, Scott S2 XLSX e tese em PDF. [Entradas e versões](../../../manifests/fase5_ext/rho_clinica_fontes.csv) | S2 comparada à S2.2. [Colônias transcritas](../../../manifests/fase5_ext/rho_colonias.csv) das páginas PDF 236–239 e conferidas por outro agente. Esse passo visual não é OCR automático. 800 previsões e sensibilidades, sem somar normalizações. |
| [Energia](ENERGIA.md) | `../scratch/energia`, [quatro arquivos](../../../manifests/fase5_ext/energia_fontes.csv) de cálculo, 377.383 bytes. Calibração em Feng versionada. | Extração por analito, reamostragem por coluna e confronto com M0–M4. A segunda leitura verifica razões e erros simples. |
| [EPR](LISOSSOMOS.md) | `../scratch/liso`, [GEO](../../../manifests/fase5_ext/liso_fontes.csv), TAR de 42.024.960 bytes | Oito matrizes compactadas, quatro pares por região antes das sensibilidades. Saídas agregadas. |
| [RNA](RNA.md) | `../scratch/rna_ext`, [entradas](../../../manifests/fase5_ext/rna_fontes.csv) de quatro séries, 879.616.156 bytes numéricos | [Unidades](../../../manifests/fase5_ext/rna_unidades.csv), contagens por organoide, classe ou arquivo, contrastes e sensibilidades. Não usa dados individuais de RUSH2A. |
| [Recuperação](CLINICA.md) | `../scratch/rho/hirami.zip`, [cinco arquivos](../../../manifests/fase5_ext/planos.csv). [Totais de PIONEER](../../../manifests/fase5_ext/pioneer.csv) extraídos documentalmente. | Confere trechos dos planos e limites algébricos. A leitura crítica das publicações continua documental. |

A rotina completa reabre originais na [contraprova](../../../scripts/fase5_ext/revisor.py) e executa os reajustes de RHO. O [parecer](PARECER.md) delimita seu alcance. A opção de obtenção não automatiza buscas bibliográficas, leitura visual, acesso por assinatura, solicitações éticas ou transferência de dados restritos. Os 267 registros em [FONTES.csv](FONTES.csv) correspondem a 236 URLs distintas e incluem os 168 registros anteriores. Uma fonte pode gerar mais de um registro. Caminhos absolutos históricos identificam os caches da execução de origem. Alguns hashes documentam metadados ou erros HTTP, jamais a obtenção do suplemento que faltou. A ausência de licença explícita não concede permissão de redistribuir a matriz.

## Painel e resumo

Abra [Painel-fase5.html](../../../Painel-fase5.html) localmente. O documento incorpora os dados do explorador e o [painel anterior](../../../Painel.html). O teste de interface é separado do ambiente numérico. Use Chromium no PATH e Python com Playwright 1.62.0. O teste bloqueia rede e verifica larguras de 390 e 1.280 px. O PDF é gerado com ReportLab em modo determinístico e a data de referência da edição.

~~~sh
python3 scripts/fase5_ext/testar_painel.py
pdfinfo relatorios/Fase5-continuidade.pdf
~~~

O [manifesto](../../../manifests/fase5_ext/integridade.csv) cobre o novo painel, o PDF, os documentos da continuidade, tabelas, figuras, scripts, testes e manifestos auxiliares. Exclui a si próprio e o registro de execução que identifica o commit verificado. Os verificadores históricos permanecem intactos. [Reprodução da edição inicial](../REPRODUZIR.md) · [Fase 4](../../fase4/REPRODUZIR.md).
