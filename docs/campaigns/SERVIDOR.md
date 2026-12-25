# Servidor dedicado · Retina Lab 2

O ambiente local pode executar o serviço enquanto o computador permanecer ativo. Para rodar sem navegador e retomar após reinício, use uma máquina Linux dedicada, com armazenamento persistente. As [unidades de serviço](../../deploy/campaigns/) são opcionais. Nenhum servidor foi contratado. Uma suspensão desliga o processamento até o retorno da máquina.

## Preparar uma instalação nova

Use Linux com systemd, cgroups v2, CPython 3.12 com venv, libseccomp.so.2, Bash, GNU coreutils, flock, OpenSSL, curl, /usr/bin/python3 e Nginx. Mantenha SQLite e checkpoints no mesmo disco local. Evite NFS. Reserve armazenamento para o histórico, arquivos temporários e gerações de restauração. O serviço web pode consumir até 1 GiB e o executor até 3 GiB e uma CPU. Os limites de campanha também se aplicam.

Coloque uma cópia limpa da revisão aprovada em `/opt/retina-lab`, pertencente a root, legível pelo usuário do serviço. Não reutilize um clone com históricos pessoais ou segredos. Preserve o SHA exato da revisão com os backups. Os comandos de instalação e manutenção a seguir pressupõem uma sessão administrativa no servidor, com a raiz desse projeto como diretório de trabalho.

~~~sh
cd /opt/retina-lab
useradd --system --user-group --no-create-home --shell /usr/sbin/nologin retina
python3.12 -m venv --without-pip .venv
install -d -m 0700 -o retina -g retina /var/lib/retina-lab /var/backups/retina-lab
install -d -m 0700 -o retina -g retina /var/lib/retina-lab/generation-0 /var/lib/retina-lab/generation-0/legacy
ln -s /var/lib/retina-lab/generation-0 /var/lib/retina-lab/live
ln -s /var/lib/retina-lab/live/legacy resultados/lab/runs
runuser -u retina -- .venv/bin/python -B -m retina_lab verify
runuser -u retina -- .venv/bin/python -B -m unittest discover -s tests/campaigns
~~~

O último link mantém as execuções da bancada v1 fora do código somente leitura. Ambos os links devem ser novos. Verifique a propriedade e permissões da geração e do diretório legacy depois da criação. Conserve a instalação do Python no mesmo local. A identidade de cada campanha inclui o ambiente e o código.

## Autenticação e rede

O serviço web usa HTTP Basic com uma credencial individual de operador. A senha deve ter pelo menos 16 caracteres. Gere uma senha longa e aleatória, guarde-a em cofre seguro e configure o arquivo privado de ambiente somente no servidor. A rotina abaixo cria o arquivo apenas na primeira instalação. O executor não recebe RETINA_AUTH.

~~~sh
install -d -m 0700 -o root -g root /etc/retina-lab
( set -eC; umask 077
  secret=$(openssl rand -hex 32)
  printf 'RETINA_AUTH=operador:%s\n' "$secret" > /etc/retina-lab/auth.env
)
install -m 0644 deploy/campaigns/*.service /etc/systemd/system/
systemd-analyze verify /etc/systemd/system/retina-{worker,web}.service
systemctl daemon-reload
systemctl enable --now retina-worker.service retina-web.service
~~~

O [console](../../deploy/campaigns/retina-web.service) exige a variável e escuta somente em 127.0.0.1 na porta 3000. O [executor](../../deploy/campaigns/retina-worker.service) trabalha em processo distinto com rede privada. Jamais use a opção de prévia privada para expor o serviço.

- Configure DNS e certificado válido para o domínio autorizado. Substitua `retina.example.org` e os caminhos de certificado em [retina.nginx.conf](../../deploy/campaigns/retina.nginx.conf). Instale o trecho na configuração HTTP do Nginx. Valide com `nginx -t` antes de aplicar `systemctl reload nginx`.
- Permita apenas HTTPS na rede privada ou VPN, sem expor a porta 3000. Desabilite servidores padrão acessíveis fora da rede autorizada. O proxy deve encaminhar Authorization e evitar cache. Não trafegue autenticação básica em HTTP aberto.
- Para rotacionar a credencial, substitua o arquivo no servidor com permissão 0600 e execute `systemctl restart retina-web`. A autenticação compartilhada não atesta a identidade dos revisores. O revisor técnico deve registrar o parecer pela CLI sob acesso administrativo controlado. Não tratar o nome digitado no painel como assinatura.

## Disponibilidade e manutenção

~~~sh
systemctl is-active retina-worker retina-web
( set -a; . /etc/retina-lab/auth.env; set +a; deploy/campaigns/check.sh )
journalctl -u retina-worker -u retina-web -n 60 --no-pager
df -h /var/lib/retina-lab /var/backups/retina-lab
~~~

A [sonda local](../../deploy/campaigns/check.sh) testa HTTP 401 sem credencial, requisita `/v2/status` com autenticação e verifica o pulso do executor registrado nos últimos 12 segundos. Para testar o proxy, use `curl --fail --user operador https://retina.example.org/v2/status` no domínio configurado. O curl pedirá a senha. Não a inclua na linha de comando. Monitore a sonda a cada minuto e investigue duas falhas consecutivas. Uma etapa longa pode atrasar o pulso. Alerta de capacidade sugerido quando o disco atingir 80%. Inspecione também campanhas em estado failed, blocked e exhausted.

Para validar a recuperação, enfileire uma campanha pequena, feche a aba e confira o histórico. Reinicie o executor durante outra campanha iniciada para teste. A conclusão deve preservar a ordem, os hashes e a contagem de decisões. O serviço não inventa trabalho quando a fila está vazia. Uma revisão diferente exige nova campanha se a identidade mudar.

## Backup consistente e restauração

A CLI `backup` copia o banco SQLite. Para salvar junto os checkpoints, o histórico da bancada anterior e o arquivo de integridade, use [snapshot.sh](../../deploy/campaigns/snapshot.sh). Reserve uma janela de manutenção. Suspenda acessos pela CLI e pare os dois serviços antes de copiar ou restaurar. Um agendamento diário nesse período é um ponto de partida. Use somente cópias confiáveis e protegidas. Os hashes detectam alterações acidentais e não autenticam a origem.

~~~sh
systemctl stop retina-web retina-worker
backup=/var/backups/retina-lab/$(date -u +%Y%m%dT%H%M%SZ)
runuser -u retina -- deploy/campaigns/snapshot.sh save /var/lib/retina-lab "$backup"
systemctl start retina-worker retina-web
~~~

Transfira a cópia validada para armazenamento cifrado externo autorizado, junto ao registro da revisão, ambiente e versão do Python. Guarde segredos e certificados separadamente. Para restaurar, use a revisão original e selecione a pasta desejada em `backup`. Em uma máquina nova, prepare o diretório e o link live conforme a instalação inicial. Execute cada passo seguinte somente após sucesso do anterior.

~~~sh
systemctl stop retina-web retina-worker
runuser -u retina -- deploy/campaigns/snapshot.sh restore /var/lib/retina-lab "$backup"
systemctl start retina-worker retina-web
( set -a; . /etc/retina-lab/auth.env; set +a; deploy/campaigns/check.sh )
~~~

O script confere SHA-256, integridade SQLite, cadeia de decisões e checkpoints em uma pasta separada. A ativação troca atomicamente o link live no mesmo volume. A geração anterior permanece disponível, sem misturar arquivos WAL das duas cópias. Se houver falha antes da troca, o link permanece intacto. Preserve os registros para diagnóstico e remova apenas gerações inativas verificadas, segundo a política de retenção local.

## Verificações nesta entrega

A sintaxe das unidades foi conferida com `systemd-analyze --user verify deploy/campaigns/*.service`, sem iniciar o systemd. Foram testados em diretórios temporários a autenticação HTTP, o pulso do executor separado, a cópia e a restauração de uma campanha e a rejeição de uma cópia corrompida sem troca da geração. A ativação de serviços de sistema e a verificação de TLS com domínio e certificado reais dependem do servidor de destino.
