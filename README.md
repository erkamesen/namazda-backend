# Namazda Backend MVP

Namazda, mahremiyet odakli cami check-in ve kapali arkadas grubu uygulamasi icin Django tabanli backend MVP'sidir.

Kurulum:

Postgres 18 + PostGIS gerekir; proje duz bir systemd servisi olarak calisir.

Yerel gelistirme (Linux):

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

Yerel gelistirme (macOS):

Homebrew'un postgis formulu kendi Postgres surumune baglidir; makinedeki
Postgres'i bozmamak icin veritabani bir konteynerde calisir, uygulama yine duz
bir Python surecidir. GeoDjango, PointField'i import edebilmek icin libgeos_c ve
libgdal ister; bunlar `shapely`/`pyogrio` tekerlerinin icinden kullanilir
(`brew install gdal` ayni isi gorur ama llvm/gcc/arrow dahil ~2 GB indirir).

```bash
docker run -d --name namazda-postgis \
  -e POSTGRES_USER=namazda -e POSTGRES_PASSWORD=namazda -e POSTGRES_DB=namazda \
  -p 5433:5432 -v namazda_pgdata:/var/lib/postgresql/data \
  imresamu/postgis:17-3.5                          # postgis/postgis'in arm64 yapisi yok
docker exec namazda-postgis psql -U namazda -d namazda \
  -c "CREATE EXTENSION IF NOT EXISTS postgis;"

python3.13 -m venv .venv && .venv/bin/pip install -e ".[dev,gis-macos]"
cp .env.example .env
# .env icinde:
#   DATABASE_URL=postgis://namazda:namazda@127.0.0.1:5433/namazda
#   GEOS_LIBRARY_PATH=<repo>/.venv/lib/python3.13/site-packages/shapely/.dylibs/libgeos_c.*.dylib
#   GDAL_LIBRARY_PATH=<repo>/.venv/lib/python3.13/site-packages/pyogrio/.dylibs/libgdal.*.dylib
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_dev
.venv/bin/python manage.py runserver 0.0.0.0:8001
```

Kutuphane yollarini bulmak icin:

```bash
find .venv -name "libgeos_c*.dylib" -o -name "libgdal*.dylib"
```

`seed_dev` idempotenttir; tekrar calistirmak veri cogaltmaz. Olusan hesaplar:
`admin@namazda.local / admin12345` ve `user1..10@namazda.local / password123`.

Telefondan test ederken `runserver 0.0.0.0:8001` kullanin ve makinenin LAN
IP'sini `DJANGO_ALLOWED_HOSTS` icine ekleyin.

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
- Kible, namaz vakitleri, cami listesi/arama/en yakin ve gunluk anonim toplamlar
  token istemez. Kalan her sey (check-in, gruplar, davetler, bildirimler, profil)
  JWT ister. Ayrinti: `docs/api.md`.
