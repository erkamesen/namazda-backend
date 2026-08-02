from __future__ import annotations

import math
from datetime import date

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.prayer_times.providers import FakePrayerTimeProvider


class DailyPrayerTimesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        provider = FakePrayerTimeProvider()
        result = provider.get_daily_times(
            latitude=float(request.query_params["latitude"]),
            longitude=float(request.query_params["longitude"]),
            date=date.fromisoformat(request.query_params["date"]),
            timezone=request.query_params["timezone"],
        )
        return Response(result.__dict__)


class QiblaView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        latitude = math.radians(float(request.query_params["latitude"]))
        longitude = math.radians(float(request.query_params["longitude"]))
        kaaba_latitude = math.radians(21.4225)
        kaaba_longitude = math.radians(39.8262)
        delta = kaaba_longitude - longitude
        x = math.sin(delta)
        y = math.cos(latitude) * math.tan(kaaba_latitude) - math.sin(latitude) * math.cos(delta)
        bearing = (math.degrees(math.atan2(x, y)) + 360) % 360
        return Response(
            {
                "bearing": round(bearing, 2),
                "reference": "true_north",
                "kaaba": {"latitude": 21.4225, "longitude": 39.8262},
            }
        )
