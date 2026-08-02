# Namazda Backend MVP

Namazda, mahremiyet odakli cami check-in ve kapali arkadas grubu uygulamasi icin Django tabanli backend MVP'sidir.

Kurulum:

Postgres 18 + PostGIS gerekir; proje duz bir systemd servisi olarak calisir.

Yerel gelistirme:

```bash
sudo apt-get install -y postgresql-18 postgresql-18-postgis-3 libgdal38 libgeos-c1t64 python3-venv
sudo -u postgres psql -c "CREATE ROLE namazda LOGIN PASSWORD 'namazda';"
sudo -u postgres psql -c "CREATE DATABASE namazda OWNER namazda;"
sudo -u postgres psql -d namazda -c "CREATE EXTENSION IF NOT EXISTS postgis;"

python3 -m venv .venv && .venv/bin/pip install -e .
cp .env.example .env          # DATABASE_URL ve DJANGO_SECRET_KEY doldurun
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_dev
.venv/bin/python manage.py runserver
```

Sunucuya kurulum (Ubuntu, tek komut):

```bash
sudo ./deploy/install.sh
```

`deploy/` altinda systemd unit'i ve nginx server block'u bulunur; ikisi de baska
bir siteyi etkilemeden yalnizca kendi kaynaklarini ekler.

Test ve kalite:

```bash
python3 -m compileall .
pytest
ruff check .
ruff format --check .
```

API dokumantasyonu:

- `/api/schema/`
- `/api/docs/`
- `/api/redoc/`

Temel notlar:

- Backend kodu bu klasordedir.
- `namazda-app/` su an bilerek bos tutuldu; context odakli dokumanlar oraya da yazildi.
- PostGIS hedef veritabani motorudur; test ortaminda sade sqlite dusurmesi tanimlandi.
