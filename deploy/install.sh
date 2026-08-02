#!/usr/bin/env bash
#
# Provision Namazda on a fresh Ubuntu host as a plain systemd service.
#
# Idempotent: safe to re-run. Does not touch any other site on the box — it
# adds its own nginx server block, its own database and its own unit.
#
#   sudo ./deploy/install.sh
#
set -euo pipefail

APP_DIR=${APP_DIR:-/opt/namazda}
REPO=${REPO:-https://github.com/erkamesen/namazda-backend.git}
DB_NAME=${DB_NAME:-namazda}
DB_USER=${DB_USER:-namazda}
PG_VERSION=${PG_VERSION:-18}

if [[ $EUID -ne 0 ]]; then
  echo "Run with sudo." >&2
  exit 1
fi

RUN_AS=${SUDO_USER:-ubuntu}

echo "==> System packages"
apt-get update -qq
# GDAL and GEOS runtime only: the -dev packages pull in a far larger tree and
# nothing here compiles against the headers.
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  "postgresql-${PG_VERSION}" "postgresql-${PG_VERSION}-postgis-3" \
  libgdal38 libgeos-c1t64 \
  python3-venv python3-dev \
  nginx git

echo "==> PostgreSQL"
systemctl enable --now "postgresql@${PG_VERSION}-main"
until sudo -u postgres psql -c 'SELECT 1' >/dev/null 2>&1; do sleep 2; done

if ! sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='${DB_USER}'" | grep -q 1; then
  DB_PASSWORD=$(openssl rand -hex 24)
  sudo -u postgres psql -qc "CREATE ROLE ${DB_USER} LOGIN PASSWORD '${DB_PASSWORD}';"
  sudo -u postgres psql -qc "CREATE DATABASE ${DB_NAME} OWNER ${DB_USER};"
  echo "    created role ${DB_USER}"
  echo "    DATABASE_URL=postgis://${DB_USER}:${DB_PASSWORD}@127.0.0.1:5432/${DB_NAME}"
  echo "    ^ put this in ${APP_DIR}/backend/.env — it is not shown again"
else
  echo "    role ${DB_USER} already exists, leaving it alone"
fi
sudo -u postgres psql -d "${DB_NAME}" -qc 'CREATE EXTENSION IF NOT EXISTS postgis;'
sudo -u postgres psql -d "${DB_NAME}" -qc "GRANT ALL ON SCHEMA public TO ${DB_USER};"

echo "==> Application"
mkdir -p "${APP_DIR}"
chown "${RUN_AS}:${RUN_AS}" "${APP_DIR}"
if [[ -d "${APP_DIR}/backend/.git" ]]; then
  sudo -u "${RUN_AS}" git -C "${APP_DIR}/backend" pull -q
else
  sudo -u "${RUN_AS}" git clone -q "${REPO}" "${APP_DIR}/backend"
fi

sudo -u "${RUN_AS}" python3 -m venv "${APP_DIR}/venv"
sudo -u "${RUN_AS}" "${APP_DIR}/venv/bin/pip" install -q --upgrade pip
sudo -u "${RUN_AS}" "${APP_DIR}/venv/bin/pip" install -q "${APP_DIR}/backend"

if [[ ! -f "${APP_DIR}/backend/.env" ]]; then
  cp "${APP_DIR}/backend/.env.example" "${APP_DIR}/backend/.env"
  chown "${RUN_AS}:${RUN_AS}" "${APP_DIR}/backend/.env"
  chmod 600 "${APP_DIR}/backend/.env"
  echo "    wrote .env from the example — set DJANGO_SECRET_KEY, DATABASE_URL"
  echo "    and DJANGO_ALLOWED_HOSTS before starting, then re-run this script"
  exit 0
fi

echo "==> Migrate and collect static"
cd "${APP_DIR}/backend"
sudo -u "${RUN_AS}" env DJANGO_SETTINGS_MODULE=config.settings.production \
  "${APP_DIR}/venv/bin/python" manage.py migrate --noinput
sudo -u "${RUN_AS}" env DJANGO_SETTINGS_MODULE=config.settings.production \
  "${APP_DIR}/venv/bin/python" manage.py collectstatic --noinput >/dev/null

echo "==> systemd"
install -m 644 "${APP_DIR}/backend/deploy/namazda.service" /etc/systemd/system/namazda.service
systemctl daemon-reload
systemctl enable --now namazda
systemctl restart namazda

echo "==> nginx"
install -m 644 "${APP_DIR}/backend/deploy/nginx-namazda.conf" /etc/nginx/sites-available/namazda
ln -sf /etc/nginx/sites-available/namazda /etc/nginx/sites-enabled/namazda
nginx -t
systemctl reload nginx

echo
echo "Done. Check with:"
echo "  systemctl status namazda"
echo "  journalctl -u namazda -n 50"
