# Reprodução da Fase 3

A edição usa Python 3.12.14, NumPy 2.3.5 e SciPy 1.17.0. Execute a partir da raiz do repositório, com asserções habilitadas. A dependência h5py do projeto também está em [requirements.txt](../scripts/requirements.txt). Os comandos de verificação abaixo usam apenas as tabelas publicadas.

```sh
python3 scripts/verificar.py
python3 scripts/verificar_fase2.py
python3 scripts/verificar_fase3.py
python3 simulacoes/verificar.py
python3 padroes-matematicos/proteinas/verificar.py
python3 padroes-matematicos/redes/verificar.py
```

O primeiro bloco reconcilia a coleção original, os cruzamentos e o painel. O verificador da Fase 3 confere os 96 símbolos, coberturas e classes, 2.700 variantes, identificadores, transcritos, direção de substituição, CpG inclusive nas bordas, seis tipos de pareamento, estatísticas médias, ajuste de testes múltiplos e a sobreposição com o ensaio de RHO. Os verificadores especializados conferem as equações, saídas de Monte Carlo, dados de estrutura, redes e controles.

## Recalcular sem novas consultas

Em uma cópia de trabalho limpa, os comandos a seguir refazem as simulações e os testes principais de sequência. A última linha permite conferir se as tabelas e o painel permaneceram idênticos. Pequenas diferenças numéricas são possíveis entre plataformas.

```sh
python3 simulacoes/modelo.py
python3 simulacoes/ancoras.py
python3 simulacoes/confrontar.py
python3 simulacoes/priorizar.py
python3 padroes-matematicos/dna/testar.py
python3 scripts/painel.py
git diff --exit-code -- simulacoes padroes-matematicos Painel.html
```

A [especificação estatística](../padroes-matematicos/protocolo.md) foi registrada antes dos contrastes no commit `e45d9fc`, após a contagem de casos. A análise de fase ampliada, os 500 novos pareamentos, a divisão do tráfego por posição e a comparação de orientações na membrana são exploratórias. Nenhum teste transforma a prioridade de pesquisa em probabilidade de cura.

## Recalcular a partir de fontes públicas

1. Execute as etapas do [atlas](../atlas-mutacional/README.md), incluindo a verificação de contexto genômico. Use os arquivos com as versões e as somas registradas. Alguns endereços das bases fornecem somente a versão mais recente.
2. Refaça os [testes de sequência](../padroes-matematicos/README.md), as análises de [rodopsina](../padroes-matematicos/proteinas/README.md) e [redes e organoides](../padroes-matematicos/redes/README.md). Para as simulações, o [método](../simulacoes/METODO.md) explica como reextrair os dados do suplemento. As pastas de cache são irmãs do repositório e não são publicadas.
3. Após obter as tabelas de rodopsina e o cache do UniProt, rode `python3 descobertas/cruzar.py` e `python3 descobertas/topologia.py`. Reconstrua o painel e execute novamente as verificações. As tabelas de entrada transcritas e as notas de prioridade são decisões editoriais documentadas, sem atualização automática.
4. Para conferir a apresentação, use `python3 scripts/testar_painel.py` e `python3 scripts/relatorio.py --fase3` com Playwright, Chromium e pypdf. O teste de navegador funciona offline nas larguras de 375 e 1.280 pixels. A impressão confere quatro páginas, links, texto e espaço antes dos rodapés. O PDF pode variar com as fontes e os metadados de geração.

Não há necessidade de dados clínicos identificáveis. Dados primários volumosos e dados pessoais devem permanecer fora do histórico público. A reprodução computacional confere os números desta edição. A validade biológica exige estudos independentes.
