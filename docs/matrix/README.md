# Retina Lab · Matrix 3.0

A pergunta desta edição é **quanto a reconstrução erra em uma medida que ficou oculta**. O primeiro experimento parte de imagens reais de tomografia de coerência óptica (OCT). A bancada também compara previsões com experimentos publicados de rodopsina, metabolismo, eletrofisiologia e tecidos. A progressão em USH2A continua em teste sintético.

[Resultados e decisões](RELATORIO.md) · [Catálogo das fontes](CATALOGO.md) · [Auditoria](AUDITORIA.md) · [Código](../../retina_matrix/) · [Testes](../../tests/matrix/) · [Manifesto da edição](../../manifests/matrix/release.json)

[Estudos do Cientista · Matrix v4](CIENTISTA_V4.md) acrescenta uma bancada sintética F1, com pré-registro, instrumentos cegados e auditoria por replay.

## Primeira execução

Na raiz desta revisão, em Linux com CPython 3.12, crie um ambiente privado. A opção de campanhas com equações isoladas conserva os requisitos de segurança da [v2](../campaigns/README.md).

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r retina_matrix/requirements.txt
python -m retina_matrix verify
python -m retina_matrix serve --port 3000
~~~

Abra [a Matrix local](http://127.0.0.1:3000/). A bancada usa os recursos gráficos locais da v2. Sem outro arquivo, os sete relatórios estão disponíveis para leitura e quatro podem ser recalculados. O console informa em `skipped` os três recálculos que ainda dependem de originais. O exemplo de OCT é uma média de 12 volumes de 19 cortes, sem alinhamento foveal. Os números principais abrangem todos os 20 volumes.

O servidor inicializa o executor de campanhas com o mesmo histórico da v2. Para trabalhar numa instalação descartável, passe `--home` com uma pasta privada vazia. Use um único executor por pasta. A rota [/v2](http://127.0.0.1:3000/v2) leva a Campanhas e [/v1](http://127.0.0.1:3000/v1) leva à primeira bancada. Os atalhos antigos com fragmento são encaminhados para a v2.

## Reproduzir os sete relatórios

A [preparação de OCT](OCT.md) identifica o ZIP de anotações e a árvore dos 530 TIFFs correspondentes. O [guia de ERG](ERG.md) identifica o arquivo original. Mantenha essas fontes em pasta privada, fora do Git e do diretório de resultados. O servidor habilita o exame de volumes individuais somente quando o acervo é configurado. Faça isso exclusivamente onde todos os operadores tenham autorização.

~~~bash
export OCT5K_ZIP=/dados/privados/OCT5k.zip
export RASTI_ROOT=/dados/privados/originais
export ERG_FILE=/dados/privados/PRAC1.TXT
fontes=(--oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE")
python -m retina_matrix verify --require-all "${fontes[@]}"
python -m unittest discover -s tests/matrix -v
python -m retina_matrix serve --port 3000 "${fontes[@]}"
~~~

A instalação de referência usa CPython 3.12.14 em Linux x86-64, NumPy 2.3.5, SciPy 1.17.0 e Pillow 13.0.0. A conferência compara o SHA-256 do JSON canônico recalculado com o da edição. Uma divergência requer investigar fontes, código e ambiente numérico. Não substitua o manifesto para fazer um resultado passar. A identidade do manifesto depende de uma cópia confiável da revisão. As análises de energia e tecido partem de agregados conferidos. As rotinas para repetir a extração a partir dos PDFs e do TAR constam nos guias específicos.

## Inspecionar uma reconstrução

1. Em **Anatomia**, escolha a amostra, a origem dos contornos de apoio e a interpolação. Os cortes ímpares fornecem apoio. A avaliação usa os pares internos, excluídos da entrada. Os controles exibem a numeração a partir de 1.
2. Arraste ou use as setas na malha. Use + e − para aproximar ou afastar, Home para restaurar. A legenda isola cada fronteira. A linha clara indica o corte em análise. A separação visual amplia a distância entre superfícies sem alterar cálculos. A profundidade 3D só expressa ordem.
3. Compare a observação com a previsão e o erro de espessura. Aponte uma coluna ou use as setas sobre um dos três quadros. A diferença entre leitores mede a dispersão dos traçados. Uma marca vermelha estreita na observação identifica coluna sem consenso, se houver. A tabela expansível permite saltar diretamente aos cortes de maior interesse.
4. **Mapa de erro** mostra o erro absoluto de espessura nos cortes ocultos. A cor é compartilhada pelas superfícies. As âncoras ficam escuras. O resultado numérico é calculado nas colunas de cada corte antes da redução gráfica. A malha suaviza a transição entre amostras. O navegador oferece uma projeção em Canvas quando falta WebGL 2.
5. **Ocultar referência** facilita a inspeção visual. O navegador já tem acesso à referência retrospectiva. Uma confirmação cega requer o [avaliador separado](VALIDACAO.md).
6. **Recalcular** repete o relatório integral da origem selecionada. **Exportar JSON** baixa o relatório agregado da edição. A página **Validação** lista cada hash e o estado do recálculo nesta sessão. Os controles de visualização não mudam o protocolo científico.

## Comandos e controles

| Finalidade | Comando ou guia |
|---|---|
| Consultar um relatório e recalcular o mesmo estudo | `python -m retina_matrix report rho` e `python -m retina_matrix run rho` |
| Identificar ensaios e entradas | [Catálogo](CATALOGO.md) com as chaves `oct`, `oct_auto`, `rho`, `energy`, `erg`, `tissue` e `progression` |
| Gerar a tabela por volume no ambiente privado | `python -m retina_matrix.volumes "$OCT5K_ZIP" --originals "$RASTI_ROOT"` |
| Avaliar futuras séries autorizadas de ATeam1.03 | `python -m retina_matrix energy-series arquivo.csv` segundo o [contrato](ENERGIA.md) |
| Planejar unidades independentes a partir de um piloto | [Dimensionamento por simulação](DIMENSIONAMENTO.md) |
| Fixar desfechos, prever, avaliar uma vez e revisar | [Custódia e revisão](VALIDACAO.md) |
| Testar a interface em servidores descartáveis | `python tests/matrix/browser.py` com Playwright Python e Chromium instalados separadamente |

O teste de interface usa as três variáveis de ambiente quando presentes. O conjunto padrão de testes de software omite testes de dados brutos que não estejam configurados. Para uma reprodução completa confira o modo estrito, a ausência de omissões nos testes e a edição do Git.

## Operação contínua

A v3 conserva os trabalhos limitados, históricos, revisão de propostas e retomada do [executor v2](../campaigns/README.md). A v3 executa um recálculo de referência por vez, sob demanda. Esses recálculos não alimentam a busca autônoma e terminam se o processo web for encerrado. O agente não pode promover o próprio modelo nem consultar as respostas privadas pelo servidor.

Em uma instalação autorizada, veja o [guia Linux da v2](../campaigns/SERVIDOR.md). Para usar a Matrix com os agregados, instale as dependências da v3 no ambiente virtual da instalação. Aplique o [complemento de serviço](../../deploy/matrix/matrix.conf) em `/etc/systemd/system/retina-web.service.d/matrix.conf` antes de ativar a unidade web. Ele mantém a pasta compartilhada com o executor e requer `RETINA_AUTH` da unidade original. A instalação em ambiente criado com `--without-pip` pode usar `python3.12 -m pip --python .venv install -r retina_matrix/requirements.txt` a partir de um Python com pip compatível.

Confira as unidades com `systemd-analyze verify`, recarregue a configuração e confira a autenticação e o pulso do executor antes de liberar acesso. O exemplo escuta em loopback e depende do TLS e dos controles de acesso do servidor de destino. A opção `--private-preview` pressupõe uma camada externa que já autentica o proprietário. Não a use para publicação aberta. A revisão científica usa contas Unix distintas e um banco externo ao serviço. O modo de servidor não concede acesso a dados clínicos.
