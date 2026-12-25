# Resiliência das campanhas

O [ensaio de ponta a ponta](../../tests/campaigns/test_runner.py) cria diretórios temporários, executa o motor v1 e usa a mesma fila SQLite da bancada. O ensaio não toca o histórico do usuário, não exige rede e não publica modelos. Os responsáveis de revisão escritos na base descartável são dados de teste.

Na raiz da revisão, em Linux com Python 3.12 e libseccomp.so.2, execute

~~~sh
python -m unittest discover -s tests/campaigns -p test_runner.py -v
~~~

## O que os nove testes conferem

| Cenário | Critério de aceite |
|---|---|
| Interrupção após o checkpoint | Interromper o processo lógico no registro da medição depois do INSERT e antes do COMMIT. Ao reabrir o registro, o desenho persiste e a transação incompleta não entra na contagem. Proibir qualquer novo passo biológico na recuperação dessa medição. Comparar ordem, conteúdo das medições, bytes contabilizados e hash final com uma execução em outra pasta. |
| Desenho ou checkpoint alterado | Alterar separadamente a intenção pendente e o hash da execução. Em cada caso, a retomada deve bloquear sem sobrescrever o checkpoint ou publicar um resultado. |
| Concorrência e comandos | Manter a trava ocupada e verificar que o segundo executor não avança. Pausar entre ensaios, retomar, cancelar e tentar retomar ou exportar a campanha cancelada. |
| Orçamento | Exercitar reserva insuficiente em disco, simular espaço livre nulo e simular estouro do limite de CPU pelo relógio do executor. Nenhum desses casos deve gerar relatório conclusivo. Verificar também a recusa de orçamentos fora da faixa. |
| Integridade e recuperação | Restaurar cópia SQLite em outro diretório, comparar a cadeia, simular troca de versão e alterar separadamente os hashes do plano e de um ensaio. |
| Reprodução e exportação | Refazer uma campanha no mesmo ambiente, verificar o ZIP por recomputação em armazenamento temporário e rejeitar alteração de semente, medição ou relatório. Os registros de ensaio exportados excluem estado oculto e leituras individuais. |
| Revisão em duas etapas | Exigir parecer técnico anterior e identidade declarada diferente na aprovação. Impedir promoção de hipótese refutada. Conferir que novas campanhas usam a equação aprovada para comparação e que campanhas antigas conservam seu conjunto congelado, inclusive durante replay. |
| Comparação entre políticas | Aceitar planos equivalentes com estratégias diferentes. Recusar troca de semente, ambiente, tamanho efetivo ou ausência de relatório. |
| Reserva de teste | Na missão A, alterar todas as médias do nível máximo 32, correspondente ao incremento 0,5. Recalcular cada decisão adaptativa e cada equação. Desenhos e parâmetros devem permanecer idênticos enquanto os erros de avaliação mudam. |

## Limites da verificação

- Uma exceção deliberada testa a fronteira da transação. Faltam ensaios de falha do dispositivo físico, perda de energia real e sistemas de arquivos remotos. O teste de trava usa dois descritores locais.
- O custo em CPU varia por execução e fica fora do hash científico. O teste verifica a ausência de duplicação de etapas confirmadas. Não há garantia de recuperar o tempo gasto por um processo morto antes de persistir sua contabilidade. O controle de orçamento por operação não substitui uma cota externa para o serviço.
- Uma cópia SQLite recupera o registro. Para conservar também o cache e checkpoints pendentes, interrompa o executor entre etapas antes de copiar a pasta de execução inteira. A restauração de um ZIP requer o mesmo motor, ambiente e fontes.
- A identificação declarada de duas pessoas no teste local verifica o fluxo de revisão. Autenticação, governança dos responsáveis e proteção das permissões em servidor são controles distintos.
- A reserva da intensidade máxima mede capacidade de extrapolação sintética. Consulte [Candidatos](CANDIDATOS.md) para a gramática, limites e interpretação dos erros.
