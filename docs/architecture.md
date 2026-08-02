# Architecture

Namazda backend moduler monolith olarak tasarlandi. Domain sinirlari `users`, `mosques`, `checkins`, `groups`, `invitations`, `notifications`, `prayer_times`, `analytics` app'leriyle ayrildi.

Servis katmani sadece is kurallarinin yogun oldugu akislarda kullanildi: check-in, group lifecycle, invitation lifecycle ve feed. Nearby mosque sorgusu PostGIS hedefiyle modellendi; fallback mesafe hesaplama util'i ile geliştirici ortami sade tutuldu.
