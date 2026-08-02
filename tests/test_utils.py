from apps.common.utils import haversine_meters


def test_haversine_returns_zero_for_same_point():
    assert haversine_meters(41.0, 29.0, 41.0, 29.0) == 0


def test_haversine_returns_positive_distance():
    assert haversine_meters(41.0, 29.0, 41.01, 29.01) > 0
