# Dedicated server · Retina Lab 2

The local environment can run the service while the computer remains active. To run without a browser and resume after restart, use a dedicated Linux machine with persistent storage. As [service units](../../deploy/campaigns/) They're optional. No server was hired. A suspension shuts off processing until the machine returns.

## Prepare a new installation

Use Linux with systemd, cgroups v2, CPython 3.12 with venv, libseccomp.so.2, Bash, GNU coreutils, freeze, OpenSSL, curl, /usr/bin/python3 and Nginx. Keep SQLite and checkpoints on the same local disk. Avoid NFS. Book storage for history, temporary files and restoration generations. The web service can consume up to 1 GiB and the worker up to 3 GiB and a CPU. The campaign limits also apply.

Put a clean copy of the approved review on `/opt/retina-lab`, belonging to root, readable by the service user. Do not reuse a clone with personal histories or secrets. Preserve the exact SHA revision with backups. The installation and maintenance commands below assume an administrative session on the server, with the root of this project as a working directory.

~~~sh
cd /opt/retina-lab
useradd --system --user-group --no-create-home --shell /usr/sbin/nologin retina
python3.12 -m venv --without-pip .venv
install -d -m 0700 -o retina -g retina /var/lib/retina-lab /var/backups/retina-lab
install -d -m 0700 -o retina -g retina /var/lib/retina-lab/generation-0 /var/lib/retina-lab/generation-0/legacy
ln -s /var/lib/retina-lab/generation-0 /var/lib/retina-lab/live
ln -s /var/lib/retina-lab/live/legacy results/lab/runs
runuser -u retina -- .venv/bin/python -B -m retina_lab verify
runuser -u retina -- .venv/bin/python -B -m unittest discover -s tests/campaigns
~~~

The last link keeps the executions of the v1 benchmark out of the read-only code. Both links must be new. Check the property and permissions of generation and legacy directory after creation. Keep Python installation in the same location. The identity of each campaign includes the environment and the code.

## Authentication and network

The web service uses HTTP Basic with an individual operator credentials. The password must be at least 16 characters long. Generate a long and random password, store it in a safe safe deposit box and set up the private environment file only on the server. The routine below creates the file only in the first installation. The executable does not receive RETINA_AUTH.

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

The [console](../../deploy/campaigns/retina-web.service) requires the variable and listens only at 127.0.0.1. at port 3000. The [executable](../../deploy/campaigns/retina-worker.service) works in a distinct process with private network. Never use the option of private preview to expose the service.

- Configure DNS and valid certificate for the authorized domain. Replace `retina.example.org` and the certificate paths in [retina.nginx.conf](../../deploy/campaigns/retina.nginx.conf). Install the snippet in the HTTP configuration of Nginx. Validate with `nginx -t` before applying `systemctl reload nginx`.
- Only allow HTTPS on private network or VPN without exposing port 3000. Disable default servers accessible outside the authorized network. The proxy should forward Authorization and avoid cache. Do not carry basic HTTP authentication open.
- To rotate the credentials, replace the file on the server with permission 0600 and run `systemctl restart retina-web`. Shared authentication does not attest to the identity of reviewers. The technical reviewer shall record the opinion by CLI under controlled administrative access. Do not treat the name typed in the panel as a signature.

## Availability and maintenance

~~~sh
systemctl is-active retina-worker retina-web
( set -a; . /etc/retina-lab/auth.env; set +a; deploy/campaigns/check.sh )
journalctl -u retina-worker -u retina-web -n 60 --no-pager
df -h /var/lib/retina-lab /var/backups/retina-lab
~~~

The [local probe](../../deploy/campaigns/check.sh) HTTP 401 test without credentials, request `/v2/status` with authentication and check the pulse of the registered executable in the last 12 seconds. To test the proxy, use `curl --fail --user operador https://retina.example.org/v2/status` in the configured domain. Curl will ask for the password. Don't include her in the command line. Monitor the probe every minute and investigate two consecutive failures. A long step could slow his pulse. Ability alert suggested when the disk reaches 80%. Also inspect campaigns in failed, blocked and exhausted state.

To validate the recovery, fill out a small campaign, close the tab and check the history. Restart the worker during another campaign initiated for testing. The conclusion must preserve order, hashes and the counting of decisions. The service doesn't invent work when the queue is empty. A different review requires a new campaign if identity changes.

## Consistent backup and restoration

The `backup` command copies the SQLite database. To save the checkpoints together, the history of the previous bench and the integrity file, use [snapshot.sh](../../deploy/campaigns/snapshot.sh). Book a maintenance window. Suspend CLI accesses and stop both services before copying or restoring. A daily schedule in this period is a starting point. Use only reliable and protected copies. Hashes detect accidental changes and do not authenticate the origin.

~~~sh
systemctl stop retina-web retina-worker
backup=/var/backups/retina-lab/$(date -u +%Y%m%dT%H%M%SZ)
runuser -u retina -- deploy/campaigns/snapshot.sh save /var/lib/retina-lab "$backup"
systemctl start retina-worker retina-web
~~~

Transfer the validated copy to authorized external encrypted storage, along with the review log, environment and Python version. Keep secrets and certificates separately. To restore, use the original revision and select the desired folder in `backup`. On a new machine, prepare the directory and link live as the initial installation. Run each next step only after the previous one has succeeded.

~~~sh
systemctl stop retina-web retina-worker
runuser -u retina -- deploy/campaigns/snapshot.sh restore /var/lib/retina-lab "$backup"
systemctl start retina-worker retina-web
( set -a; . /etc/retina-lab/auth.env; set +a; deploy/campaigns/check.sh )
~~~

The script checks SHA-256, SQLite integrity, decision chain and checkpoints in a separate folder. The activation atomically changes the link live in the same volume. The previous generation remains available without mixing WAL files from both copies. If there is a failure before the exchange, the link remains intact. Preserve the records for diagnosis and remove only inactive generations verified, according to local retention policy.

## Checks on this delivery

The syntax of the units was checked with `systemd-analyze --user verify deploy/campaigns/*.service`, without starting the systemd. HTTP authentication, separate executable pulse, copying and restoring a campaign, and rejecting a corrupted copy without generation exchange have been tested in temporary directories. Activation of system services and verification of TLS with real domain and certificate depend on the destination server.
