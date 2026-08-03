# Development

Yerel gelistirme icin Postgres + PostGIS ve bir venv gerekir; adimlar README'de
(Linux ve macOS icin ayri ayri). Proje Docker kullanmaz; hem gelistirmede hem
sunucuda duz bir Python surecidir (sunucuda systemd ile yonetilir). macOS'ta
yalnizca *veritabani* konteynerde calisir, cunku Homebrew'un postgis paketi
makinedeki Postgres surumune baglidir.

## GEOS/GDAL

`Mosque.location` bir `PointField` oldugu icin Django, modeli import ederken
libgeos_c ve libgdal'i yuklemek zorundadir — veritabani sorgusu yapilmasa bile.

- Ubuntu: `libgdal38` + `libgeos-c1t64` paketleri, ekstra ayar gerekmez.
- macOS: yukleyici bunlari `/usr/lib` disinda birakir; `.env` icindeki
  `GEOS_LIBRARY_PATH` / `GDAL_LIBRARY_PATH` ile yol verilir. Iki kaynak da olur:
  `pip install -e ".[gis-macos]"` (kucuk) veya `brew install gdal` (buyuk).

Bu iki degisken `config/settings/base.py` icinde okunur ve tanimsizken Django
kendi otomatik aramasina duser; sunucuda bos birakilir.

## Namaz vakitleri

`apps/prayer_times/providers.py` icindeki `AstronomicalPrayerTimeProvider`
vakitleri gunes konumundan hesaplar; disariya istek atilmaz, bu yuzden yerelde
internet olmadan da calisir. Aci konvansiyonu `.env` ile degistirilebilir
(`PRAYER_TIMES_FAJR_ANGLE`, `PRAYER_TIMES_ISHA_ANGLE`,
`PRAYER_TIMES_ASR_SHADOW_FACTOR`). `FakePrayerTimeProvider` sabit tablo
dondurur ve yalnizca yanit sekli test edilirken kullanilir.

## Seed

`manage.py seed_dev` idempotenttir: 11 kullanici, 10 cami, 3 grup, ornek
check-in'ler, bir namaz daveti ve birkac bildirim olusturur. Tekrar
calistirildiginda mevcut kayitlari cogaltmaz.

Hesaplar: `admin@namazda.local / admin12345`, `user1..10@namazda.local /
password123`.
