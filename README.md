# Namazda Backend MVP

Namazda, mahremiyet odakli cami check-in ve kapali arkadas grubu uygulamasi icin Django tabanli backend MVP'sidir.

Kurulum:

```bash
cp .env.example .env
docker compose up --build
docker compose exec api python manage.py migrate
docker compose exec api python manage.py seed_dev
```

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
