#!/bin/bash
# One-step setup for an Ubuntu server (Oracle Cloud, any VPS).
#
# Usage (run in the folder that contains python-class-site.zip):
#   sudo bash setup_server.sh                                   # site on http://<server-ip>
#   sudo bash setup_server.sh python.example.com you@email.com  # + your domain with free HTTPS
#
# Safe to run again (for example after you point your domain at the server,
# or to install an updated python-class-site.zip - your data is kept).
set -e
DOMAIN="$1"
EMAIL="$2"
APP_DIR=/opt/python-class-site
DATA_DIR=/var/lib/python-class
SRC_ZIP="$(pwd)/python-class-site.zip"

if [ "$(id -u)" != 0 ]; then echo "Please run with sudo:  sudo bash setup_server.sh $*"; exit 1; fi
if [ ! -f "$SRC_ZIP" ]; then echo "python-class-site.zip not found in $(pwd)"; exit 1; fi
say() { echo; echo "==> $*"; }

say "Installing system packages (takes a few minutes)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q python3 python3-venv unzip nginx certbot python3-certbot-nginx iptables-persistent >/dev/null

# Small servers (1 GB RAM): add 1 GB swap so nothing runs out of memory
if [ ! -f /swapfile ] && [ "$(free -m | awk '/Mem:/{print $2}')" -lt 2000 ]; then
  say "Adding swap space"
  fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

say "Installing the site into $APP_DIR"
id pyclass >/dev/null 2>&1 || useradd --system --home "$DATA_DIR" --shell /usr/sbin/nologin pyclass
mkdir -p "$DATA_DIR"
TMP=$(mktemp -d)
unzip -q "$SRC_ZIP" -d "$TMP"
rm -rf "$APP_DIR.new" && mv "$TMP/python-class-site" "$APP_DIR.new" && rm -rf "$TMP"
rm -rf "$APP_DIR.new/data"
rm -rf "$APP_DIR.old"; [ -d "$APP_DIR" ] && mv "$APP_DIR" "$APP_DIR.old"
mv "$APP_DIR.new" "$APP_DIR"
python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install -q --upgrade pip
"$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"
chown -R root:root "$APP_DIR"
chown -R pyclass:pyclass "$DATA_DIR"
chmod 750 "$DATA_DIR"

say "Checking the questions and solutions"
sudo -u pyclass env PYCLASS_DATA="$DATA_DIR" "$APP_DIR/venv/bin/python" "$APP_DIR/validate_content.py"

say "Creating the background service"
cat > /etc/systemd/system/python-class.service <<EOF
[Unit]
Description=Python Class website
After=network.target

[Service]
User=pyclass
Group=pyclass
WorkingDirectory=$APP_DIR
Environment=PYCLASS_DATA=$DATA_DIR
Environment=PYCLASS_HOST=127.0.0.1
Environment=PYCLASS_BEHIND_PROXY=1
Environment=PYCLASS_PYTHON=$APP_DIR/venv/bin/python
Environment=TZ=${PYCLASS_TZ:-Asia/Kolkata}
ExecStart=$APP_DIR/venv/bin/python $APP_DIR/app.py --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now python-class >/dev/null 2>&1
systemctl restart python-class

say "Configuring the web server (nginx)"
cat > /etc/nginx/sites-available/python-class <<EOF
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name ${DOMAIN:-_};
    client_max_body_size 2m;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-Host \$host;
        proxy_read_timeout 120s;
    }
}
EOF
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/python-class /etc/nginx/sites-enabled/python-class
nginx -t -q && systemctl reload nginx

say "Opening ports 80 and 443 in the server firewall"
for p in 80 443; do
  iptables -C INPUT -p tcp --dport $p -j ACCEPT 2>/dev/null || iptables -I INPUT -p tcp --dport $p -j ACCEPT
done
netfilter-persistent save >/dev/null 2>&1 || true

IP=$(curl -s -4 --max-time 5 https://ifconfig.me || hostname -I | awk '{print $1}')
sleep 2
if curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/login | grep -qE "200|302"; then
  say "The site is running."
else
  say "WARNING: the site did not answer. Show the log with:  sudo journalctl -u python-class -n 50"
fi

if [ -n "$DOMAIN" ]; then
  DNS_IP=$(getent ahostsv4 "$DOMAIN" | awk '{print $1; exit}')
  if [ "$DNS_IP" = "$IP" ]; then
    say "Getting a free HTTPS certificate for $DOMAIN"
    if [ -n "$EMAIL" ]; then M="-m $EMAIL"; else M="--register-unsafely-without-email"; fi
    certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos $M --redirect && HTTPS_OK=1
  else
    say "$DOMAIN does not point to this server yet (it points to: ${DNS_IP:-nothing})."
    echo "    Add a DNS 'A' record for it with value $IP, wait 10-30 minutes,"
    echo "    then run this script again with the same command to turn on HTTPS."
  fi
fi

echo
echo "================================================================"
if [ -n "$HTTPS_OK" ]; then
  echo "  Open:  https://$DOMAIN"
else
  echo "  Open:  http://$IP"
  [ -n "$DOMAIN" ] && echo "  (https://$DOMAIN will work after the DNS step above)"
fi
echo "  First visit: create the teacher account."
echo "  Your data is kept in $DATA_DIR (back up classroom.db)."
echo "================================================================"
