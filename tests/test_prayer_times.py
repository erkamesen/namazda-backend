from datetime import date

from apps.prayer_times.providers import AstronomicalPrayerTimeProvider

ISTANBUL = (41.0082, 28.9784)
TROMSO = (69.6492, 18.9553)  # Above the arctic circle: no astronomical twilight in June.


def _minutes(value: str) -> int:
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def _times(latitude, longitude, day, timezone="Europe/Istanbul"):
    provider = AstronomicalPrayerTimeProvider()
    return provider.get_daily_times(
        latitude=latitude, longitude=longitude, date=day, timezone=timezone
    )


def test_prayer_times_are_in_order():
    times = _times(*ISTANBUL, date(2026, 8, 3))
    ordered = [times.fajr, times.sunrise, times.dhuhr, times.asr, times.maghrib, times.isha]
    assert [_minutes(value) for value in ordered] == sorted(_minutes(value) for value in ordered)


def test_sunrise_and_maghrib_are_symmetric_around_solar_noon():
    times = _times(*ISTANBUL, date(2026, 8, 3))
    before_noon = _minutes(times.dhuhr) - _minutes(times.sunrise)
    after_noon = _minutes(times.maghrib) - _minutes(times.dhuhr)
    assert abs(before_noon - after_noon) <= 2


def test_istanbul_solar_noon_stays_in_the_expected_band_all_year():
    # Turkey is permanently on UTC+3 while Istanbul sits at 29°E, so solar noon
    # lands early in the afternoon and only drifts with the equation of time.
    for month in range(1, 13):
        times = _times(*ISTANBUL, date(2026, month, 15))
        assert 12 * 60 + 45 <= _minutes(times.dhuhr) <= 13 * 60 + 30, times.dhuhr


def test_days_get_longer_towards_the_summer_solstice():
    winter = _times(*ISTANBUL, date(2026, 12, 21))
    summer = _times(*ISTANBUL, date(2026, 6, 21))
    winter_day = _minutes(winter.maghrib) - _minutes(winter.sunrise)
    summer_day = _minutes(summer.maghrib) - _minutes(summer.sunrise)
    assert summer_day - winter_day > 240


def test_dst_offset_is_applied_for_zones_that_observe_it():
    # Berlin is UTC+1 in January and UTC+2 in July; the timetable has to move
    # with the clock rather than with the raw longitude.
    winter = _times(52.52, 13.405, date(2026, 1, 15), timezone="Europe/Berlin")
    summer = _times(52.52, 13.405, date(2026, 7, 15), timezone="Europe/Berlin")
    assert 55 <= _minutes(summer.dhuhr) - _minutes(winter.dhuhr) <= 65


def test_polar_day_falls_back_to_the_nearest_usable_latitude():
    # The sun never sets in Tromsø in June, so there is no sunset to anchor to.
    # The timetable still has to be complete and in order.
    times = _times(*TROMSO, date(2026, 6, 21), timezone="Europe/Oslo")
    ordered = [times.fajr, times.sunrise, times.dhuhr, times.asr, times.maghrib, times.isha]
    assert [_minutes(value) for value in ordered] == sorted(_minutes(value) for value in ordered)


def test_short_summer_night_still_produces_fajr_and_isha():
    # Berlin in June has a sunrise and a sunset but no 18° twilight between
    # them; fajr and isha come from splitting the night instead.
    times = _times(52.52, 13.405, date(2026, 6, 21), timezone="Europe/Berlin")
    assert times.fajr and times.isha
    assert _minutes(times.sunrise) < _minutes(times.dhuhr) < _minutes(times.maghrib)


def test_unknown_timezone_falls_back_to_the_server_zone():
    fallback = _times(*ISTANBUL, date(2026, 8, 3), timezone="Mars/Olympus")
    istanbul = _times(*ISTANBUL, date(2026, 8, 3), timezone="Europe/Istanbul")
    assert fallback.dhuhr == istanbul.dhuhr
