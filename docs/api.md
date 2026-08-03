# API

Tum endpoint'ler `/api/v1/` altindadir. Auth, mosques, checkins, groups, prayer invitations, notifications, prayer times, qibla ve stats endpoint'leri router ve explicit paths ile acildi.

## Erisim

Uygulama kimseyi uye olmaya zorlamaz. Asagidaki uclar token istemez (`AllowAny`,
`public` throttle scope'u ile, varsayilan 120/dakika):

| Endpoint | Aciklama |
| --- | --- |
| `GET /api/v1/qibla/` | Kible yonu (derece, gercek kuzey referansli) |
| `GET /api/v1/prayer-times/daily/` | Gunluk namaz vakitleri |
| `GET /api/v1/mosques/` | Cami listesi |
| `GET /api/v1/mosques/{id}/` | Cami detayi |
| `GET /api/v1/mosques/nearby/` | En yakin camiler |
| `GET /api/v1/mosques/search/` | Cami arama |
| `GET /api/v1/stats/today/` | Anonim gunluk toplamlar |

Geri kalan her sey (check-in, gruplar, davetler, bildirimler, profil, gizlilik
ayarlari, feed) JWT ister; bunlar kisiye bagli veriler oldugu icin hesapsiz
calisamaz.

## Public uclarin parametreleri

`GET /api/v1/qibla/?latitude=41.0082&longitude=28.9784`

```json
{"bearing": 151.66, "reference": "true_north", "kaaba": {"latitude": 21.4225, "longitude": 39.8262}}
```

`GET /api/v1/prayer-times/daily/?latitude=41.0082&longitude=28.9784&date=2026-08-03&timezone=Europe/Istanbul`

`date` verilmezse bugun, `timezone` verilmezse sunucu saat dilimi kullanilir.
Vakitler `AstronomicalPrayerTimeProvider` ile hesaplanir (Diyanet konvansiyonu:
18°/17°, ikindi golge carpani 1); harici bir servise cikilmaz.

```json
{
  "date": "2026-08-03", "timezone": "Europe/Istanbul",
  "fajr": "04:16", "sunrise": "06:01", "dhuhr": "13:16",
  "asr": "17:07", "maghrib": "20:22", "isha": "22:00",
  "source": "astronomical"
}
```

`GET /api/v1/mosques/nearby/?latitude=41.0082&longitude=28.9784&radius=5000&limit=20`

`radius` metre cinsindendir (en fazla 50000), `limit` en fazla 50'dir. PostGIS
uzerinde mesafe filtresi ve siralamasi veritabaninda yapilir; PostGIS olmayan
bir motorda (test ayarlarindaki sqlite) bounding box + haversine'e duser.

Eksik veya hatali parametre 400 dondurur:

```json
{"error": {"code": "validation_error", "message": "İstek doğrulanamadı.", "details": {"latitude": "Bu alan zorunludur."}}}
```

Hata formati:

```json
{
  "error": {
    "code": "checkin_too_far",
    "message": "Bu camide check-in yapabilmek için camiye daha yakın olmalısınız.",
    "details": {}
  }
}
```
