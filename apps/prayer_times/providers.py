from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass
class DailyPrayerTimes:
    date: str
    timezone: str
    fajr: str
    sunrise: str
    dhuhr: str
    asr: str
    maghrib: str
    isha: str
    source: str


class PrayerTimeProvider(Protocol):
    def get_daily_times(self, latitude: float, longitude: float, date: date, timezone: str) -> DailyPrayerTimes: ...


class FakePrayerTimeProvider:
    def get_daily_times(self, latitude: float, longitude: float, date: date, timezone: str) -> DailyPrayerTimes:
        return DailyPrayerTimes(
            date=str(date),
            timezone=timezone,
            fajr="04:21",
            sunrise="05:58",
            dhuhr="13:12",
            asr="17:05",
            maghrib="20:16",
            isha="21:47",
            source="fake",
        )
