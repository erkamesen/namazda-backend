# API

Tum endpoint'ler `/api/v1/` altindadir. Auth, mosques, checkins, groups, prayer invitations, notifications, prayer times, qibla ve stats endpoint'leri router ve explicit paths ile acildi.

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
