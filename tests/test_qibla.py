from math import isclose


def calculate_bearing(latitude: float, longitude: float) -> float:
    import math

    latitude = math.radians(latitude)
    longitude = math.radians(longitude)
    kaaba_latitude = math.radians(21.4225)
    kaaba_longitude = math.radians(39.8262)
    delta = kaaba_longitude - longitude
    x = math.sin(delta)
    y = math.cos(latitude) * math.tan(kaaba_latitude) - math.sin(latitude) * math.cos(delta)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def test_istanbul_qibla_bearing_within_tolerance():
    assert isclose(calculate_bearing(41.0082, 28.9784), 151.0, abs_tol=5.0)
