# Check-In Rules

- Mesafe backend tarafinda hesaplanir.
- Varsayilan limit `CHECKIN_MAX_DISTANCE_METERS` ile yonetilir.
- Koordinat yoksa `unverified`, esik disindaysa hata doner.
- Duplicate pencere `CHECKIN_DUPLICATE_WINDOW_MINUTES` ile yonetilir.
- Soft delete benzeri yaklasim icin `is_deleted` alani kullanildi.
