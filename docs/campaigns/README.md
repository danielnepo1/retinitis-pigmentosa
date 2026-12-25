# Retina Lab 2 · Campanhas autônomas e Matrix

O agente propõe uma pergunta quantitativa, registra as previsões concorrentes antes da medição, chama o motor v1, analisa apenas observações e escolhe o próximo desenho. Ao terminar, busca equações alternativas em isolamento e mostra a evidência publicada separadamente. O programa roda localmente, sem API de IA, sem credenciais externas e sem acesso à rede pelo processo que ajusta os candidatos.

[Resultados e limites](RELATORIO.md) · [Matrix](MATRIX.md) · [Instrumentos](INSTRUMENTOS.md) · [Evidência](EVIDENCIAS.md) · [Modelos candidatos](CANDIDATOS.md) · [Retomada](RESILIENCIA.md) · [Servidor](SERVIDOR.md)

## Abrir o laboratório

Use uma cópia completa desta revisão em Linux com CPython 3.12 e libseccomp.so.2. No Windows use Linux via WSL2. Execute na raiz do repositório.

~~~sh
python -m retina_lab verify
python -m retina_campaigns serve
~~~

Abra [o painel local](http://127.0.0.1:3000/). No primeiro uso, clique em **Nova campanha** e escolha **Energia dos fotorreceptores**. Com os valores padrão, serão até 30 simulações em cinco modelos. A fila aparece em **Campanhas**. Fechar a aba mantém o processo ativo enquanto o serviço estiver rodando. Uma cópia nova começa sem histórico. Para montar uma área separada com os seis exemplos usados no relatório, execute os dois comandos abaixo com o outro servidor parado ou escolha outra porta.

~~~sh
python tests/campaigns/reference.py --populate retina_campaigns/runtime/exemplos
python -m retina_campaigns --home retina_campaigns/runtime/exemplos serve --port 3001
~~~

Abra [os exemplos](http://127.0.0.1:3001/). Em **Matrix 3D**, escolha dois ensaios da campanha, ajuste o tempo e alterne as camadas. A barra sob a retina mostra as médias sintéticas dos cenários A e B selecionados. Cada gráfico tem seu próprio canal, controle e escala. O mapa IDUA tem duas medições regionais estáticas de EPR saudável. Em **Descobertas**, confira as limitações antes de interpretar os resultados. Em **Instrumentos**, veja por que um ensaio permanece bloqueado.

A [bancada v1](http://127.0.0.1:3000/v1) conserva seus projetos, protocolos, caderno, reanálises, controles e histórico. As campanhas usam área própria. A base é [855a66f](https://github.com/danielnepo1/retinose-pigmentar/commit/855a66f205cfa989ec3143350c77e8f6523439ee), com a integração da v1 em revisão separada. As pastas, dados e hashes anteriores são preservados.

## Configurar a autonomia

| Missão | Pergunta | Limite padrão | Mínimo para três níveis completos |
|---|---|---:|---:|
| A | Alterar o tráfego de RHO muda o sinal no modelo? | 8 | 3 |
| B | Em que incremento os modelos M0 a M4 divergem em ATP? | 30 | 15 |
| C | O marcador glial identifica o destino celular? | 8 | 3 |
| D | Quais relações entre os três domínios têm medições conjuntas? | 42 | 21 |

A validação das equações exige pelo menos três intensidades distintas por mecanismo com cobertura temporal suficiente. Um orçamento menor gera um relatório parcial quanto à cobertura. O agente pode se abster de propor equações. O tempo sintético τ assume os valores 0 a 4. As séries não o convertem em tempo fisiológico.

- **Adaptativa** explora intervalos de maior largura e maior variação observada. **Grade fixa** usa a largura. **Aleatória** sorteia pontos sem reposição. O teste de três estratégias usa a mesma semente e orçamento. A estratégia adaptativa é experimental.
- **Execução contínua** aceita 1 a 30 campanhas por série e intervalo de 0 a 168 horas entre conclusão e próxima partida. Zero inicia o próximo ciclo assim que houver vaga. A semente inicial aumenta uma unidade por ciclo. Os planos, versões e comparadores ficam congelados desde a criação da série. O resultado de um ciclo não substitui os controles do próximo.
- **Pausa** vale entre operações. Uma medição iniciada pode terminar. Pausar antes de publicar o relatório impede a conclusão até a retomada. Cancelar uma série conserva resultados já concluídos. Falha, bloqueio ou cancelamento de uma campanha interrompem as dependentes. Reiniciar o serviço recupera a fila no disco. Se a versão mudou, a retomada fica bloqueada.
- **Limites** por campanha incluem 1 a 100 simulações, 2 a 32 réplicas, 1 a 3.600 segundos de CPU, 1 a 512 MiB de dados e 128 a 2.048 MiB de espaço de endereçamento para o executor. O padrão usa 8 réplicas, semente 42, 120 s, 64 MiB e 512 MiB. Um único executor trabalha por diretório. CPU e volume dos resultados são contabilizados por operação. Incluem checkpoints lógicos e relatório, com custos de sistema de arquivos e banco à parte. A instalação dedicada acrescenta limites do sistema operacional.
- O serviço aguarda novas instruções quando não há trabalho. A instalação [em servidor Linux](SERVIDOR.md) usa serviços separados, autenticação, proxy HTTPS, monitoramento e restauração. Uma máquina suspensa só retoma a pesquisa ao voltar.

## Linha de comando

O subcomando `run` enfileira uma campanha e trabalha até esgotar a fila pronta. Use `create` ou `series` quando o servidor já estiver ativo. O identificador de uma série é o da primeira campanha. Substitua os nomes em maiúsculas pelos identificadores exibidos. Use sempre a mesma opção `--home PASTA` antes do subcomando, ou a variável `RETINA_HOME`. O padrão fica em `retina_campaigns/runtime`, fora do Git.

~~~sh
python -m retina_campaigns run A --limit 8
python -m retina_campaigns create B --policy adaptive --replicas 8 --seed 42
python -m retina_campaigns series C --cycles 3 --hours 24
python -m retina_campaigns list
python -m retina_campaigns pause ID
python -m retina_campaigns resume ID
python -m retina_campaigns cancel-series ID_SERIE
python -m retina_campaigns worker --once
python -m retina_campaigns show ID
python -m retina_campaigns evidence D
python -m retina_campaigns library "rodopsina trafficking"
python -m retina_campaigns compare ID1 ID2 ID3
python -m retina_campaigns replay ID
python -m retina_campaigns worker --once
python -m retina_campaigns export ID campanha.zip
python -m retina_campaigns verify campanha.zip
~~~

O ZIP inclui plano, identidades, medições agregadas, decisões, referências, relatório e auditoria. A verificação usa a mesma revisão, dados, Python, arquitetura e libc. Ela recomputa as simulações em diretório temporário e confere o hash científico. O histórico operacional inclui nomes declarados e pareceres, fora do hash científico. Confira a privacidade e o destino antes de compartilhar o arquivo.

## Revisar um candidato

Em **Revisão**, abra uma equação para conferir treino, reserva, transformação, erros, resíduos e abstenções. Um responsável técnico verifica o pacote e registra o parecer pela CLI em ambiente de acesso controlado.

~~~sh
python -m retina_campaigns review ID PROPOSTA technical --actor "RESPONSÁVEL" --note "PARECER"
~~~

Após recarregar a página, outra pessoa registra aprovação ou rejeição com justificativa. Apenas candidatos exploratórios com isolamento bem-sucedido são elegíveis. A decisão final daquele registro é permanente. Uma aprovação habilita comparação em novas campanhas na mesma edição. O integrador v1, as fontes e as campanhas já criadas permanecem intactos. Nomes declarados exigem controle de acesso organizacional. O agente não emite parecer técnico nem aprova equações.

## Interfaces e verificação

- `GET /v2/config` e `GET /v2/status` mostram configuração, fila e pulso. `GET /v2/campaigns/ID` inclui plano, medições e caderno. `GET /v2/export/ID.zip` exige conclusão. A biblioteca local fica em `/v2/library?q=...`, os relatórios em `/v2/evidence/A` a `D` e a auditoria instrumental em `/v2/instruments/rho`.
- Os pedidos POST usam JSON e cabeçalho `X-Retina: 2`. `/v2/campaigns` aceita ao menos `{"mission":"B"}`. Para `/v2/series`, use `{"plan":{"mission":"C"},"cycles":3,"hours":24}`. As ações ficam sob `/v2/campaigns/ID/` com `pause`, `resume`, `cancel`, `replay` ou `review`. `/v2/series/ID/cancel` interrompe a série. `/v2/compare` aceita o campo `ids` com dois a três identificadores distintos.
- Os serviços de interface e execução usam a mesma pasta SQLite local em WAL. Somente o executor acessa os estados através do agendador v1. Uma reprodução divergente bloqueia a conclusão. [Mecanismo e testes de resiliência](RESILIENCIA.md).

~~~sh
python -m unittest discover -s tests/lab -q
python -m unittest discover -s tests/campaigns -q
python tests/campaigns/restart.py
python tests/campaigns/reference.py
python tests/campaigns/benchmark.py
~~~

O teste adicional `python tests/campaigns/browser.py` usa Playwright e Chromium local. A interface distribui Three.js, ícones Lucide e a fonte Inter com licenças em [web](../../retina_campaigns/web) e [dashboard](../../retina_lab/dashboard). A execução do laboratório dispensa a instalação do Playwright.
