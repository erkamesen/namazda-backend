from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, time
from typing import Protocol
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings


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


#: Highest latitude whose timetable is still used verbatim inside the polar
#: circles; beyond it the sun can stay up (or down) for the whole day.
POLAR_FALLBACK_LATITUDE = 48.5


class PrayerTimeProvider(Protocol):
    def get_daily_times(
        self, latitude: float, longitude: float, date: date, timezone: str
    ) -> DailyPrayerTimes: ...


class FakePrayerTimeProvider:
    """Fixed timetable, kept for tests that only care about the response shape."""

    def get_daily_times(
        self, latitude: float, longitude: float, date: date, timezone: str
    ) -> DailyPrayerTimes:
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


class AstronomicalPrayerTimeProvider:
    """Solar-position based timetable — no third party service involved.

    Uses the conventional twilight-angle method: fajr and isha are the moments
    the sun sits a fixed number of degrees below the horizon, asr is defined by
    shadow length. The angles default to the Diyanet convention (18°/17°, shadow
    factor 1) and are configurable through settings.

    Turkey is unaffected by the high-latitude cases below: even at its northern
    edge the sun still passes 18° under the horizon every night of the year.

    Above roughly 48° the summer twilight never gets that deep, and fajr/isha
    fall back to halves of the night. Inside the polar circles there is no
    sunrise at all for part of the year, and the whole timetable falls back to
    the nearest latitude that still has one.
    """

    def __init__(
        self,
        fajr_angle: float | None = None,
        isha_angle: float | None = None,
        asr_shadow_factor: float | None = None,
    ) -> None:
        self.fajr_angle = fajr_angle if fajr_angle is not None else settings.PRAYER_TIMES_FAJR_ANGLE
        self.isha_angle = isha_angle if isha_angle is not None else settings.PRAYER_TIMES_ISHA_ANGLE
        self.asr_shadow_factor = (
            asr_shadow_factor
            if asr_shadow_factor is not None
            else settings.PRAYER_TIMES_ASR_SHADOW_FACTOR
        )

    def get_daily_times(
        self, latitude: float, longitude: float, date: date, timezone: str
    ) -> DailyPrayerTimes:
        offset_hours = _utc_offset_hours(timezone, date)
        julian_day = _julian_day(date) - longitude / 360.0
        declination, equation_of_time = _sun_position(julian_day)

        times = self._compute(latitude, longitude, offset_hours, declination, equation_of_time)
        if times is None:
            # Polar day or night: there is no sunrise to anchor to, so the
            # timetable of the nearest latitude that still has one is used.
            fallback_latitude = math.copysign(POLAR_FALLBACK_LATITUDE, latitude)
            times = self._compute(
                fallback_latitude, longitude, offset_hours, declination, equation_of_time
            )

        fajr, sunrise, dhuhr, asr, maghrib, isha = times
        return DailyPrayerTimes(
            date=str(date),
            timezone=timezone,
            fajr=_format_hours(fajr),
            sunrise=_format_hours(sunrise),
            dhuhr=_format_hours(dhuhr),
            asr=_format_hours(asr),
            maghrib=_format_hours(maghrib),
            isha=_format_hours(isha),
            source="astronomical",
        )

    def _compute(
        self,
        latitude: float,
        longitude: float,
        offset_hours: float,
        declination: float,
        equation_of_time: float,
    ) -> tuple[float, float, float, float, float, float] | None:
        """Decimal-hour times, or None where the sun does not rise or set."""
        dhuhr = 12 + offset_hours - longitude / 15.0 - equation_of_time

        sunrise = _sun_angle_time(0.833, dhuhr, latitude, declination, ascending=True)
        maghrib = _sun_angle_time(0.833, dhuhr, latitude, declination, ascending=False)
        if sunrise is None or maghrib is None:
            return None

        fajr = _sun_angle_time(self.fajr_angle, dhuhr, latitude, declination, ascending=True)
        isha = _sun_angle_time(self.isha_angle, dhuhr, latitude, declination, ascending=False)

        # Asr: the shadow is `factor` times the object plus its noon shadow.
        asr_altitude = -math.degrees(
            math.atan(
                1 / (self.asr_shadow_factor + math.tan(math.radians(abs(latitude - declination))))
            )
        )
        asr = _sun_angle_time(asr_altitude, dhuhr, latitude, declination, ascending=False)
        if asr is None:
            asr = dhuhr + (maghrib - dhuhr) * 0.7

        # The sun rises and sets but never reaches the twilight angles: split
        # the night, which is the usual convention at those latitudes.
        night = (sunrise + 24) - maghrib
        if fajr is None:
            fajr = sunrise - night / 2
        if isha is None:
            isha = maghrib + night / 2

        return fajr, sunrise, dhuhr, asr, maghrib, isha


def get_prayer_time_provider() -> PrayerTimeProvider:
    """Single place the API asks for a provider, so it can be swapped later."""
    return AstronomicalPrayerTimeProvider()


def _utc_offset_hours(timezone: str, day: date) -> float:
    """Offset of `timezone` at local noon on `day`, in hours (DST aware)."""
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        zone = ZoneInfo(settings.TIME_ZONE)
    offset = datetime.combine(day, time(12, 0), tzinfo=zone).utcoffset()
    return offset.total_seconds() / 3600 if offset else 0.0


def _julian_day(day: date) -> float:
    year, month = day.year, day.month
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day.day + b - 1524.5


def _sun_position(julian_day: float) -> tuple[float, float]:
    """Sun declination in degrees and the equation of time in hours."""
    d = julian_day - 2451545.0
    mean_anomaly = (357.529 + 0.98560028 * d) % 360
    mean_longitude = (280.459 + 0.98564736 * d) % 360
    ecliptic_longitude = (
        mean_longitude
        + 1.915 * math.sin(math.radians(mean_anomaly))
        + 0.020 * math.sin(math.radians(2 * mean_anomaly))
    ) % 360
    obliquity = 23.439 - 0.00000036 * d

    declination = math.degrees(
        math.asin(math.sin(math.radians(obliquity)) * math.sin(math.radians(ecliptic_longitude)))
    )
    right_ascension = (
        math.degrees(
            math.atan2(
                math.cos(math.radians(obliquity)) * math.sin(math.radians(ecliptic_longitude)),
                math.cos(math.radians(ecliptic_longitude)),
            )
        )
        / 15.0
    ) % 24
    equation_of_time = mean_longitude / 15.0 - right_ascension
    # Wrap into the real ±20 minute range instead of a 24 hour jump.
    if equation_of_time > 12:
        equation_of_time -= 24
    elif equation_of_time < -12:
        equation_of_time += 24
    return declination, equation_of_time


def _sun_angle_time(
    angle: float, dhuhr: float, latitude: float, declination: float, *, ascending: bool
) -> float | None:
    """Local time at which the sun sits `angle` degrees below the horizon.

    Returns None when the sun never reaches that angle on the given day.
    """
    denominator = math.cos(math.radians(declination)) * math.cos(math.radians(latitude))
    if denominator == 0:
        return None
    numerator = -math.sin(math.radians(angle)) - math.sin(math.radians(declination)) * math.sin(
        math.radians(latitude)
    )
    cosine = numerator / denominator
    if not -1 <= cosine <= 1:
        return None
    hour_angle = math.degrees(math.acos(cosine)) / 15.0
    return dhuhr - hour_angle if ascending else dhuhr + hour_angle


def _format_hours(value: float) -> str:
    """Round a decimal hour to the nearest minute and wrap it into the day."""
    total_minutes = round(value * 60) % (24 * 60)
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"
