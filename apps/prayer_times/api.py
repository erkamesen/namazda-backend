from __future__ import annotations

import math

from django.conf import settings
from django.utils import timezone as django_timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.common.params import get_date, get_float
from apps.prayer_times.providers import get_prayer_time_provider

KAABA_LATITUDE = 21.4225
KAABA_LONGITUDE = 39.8262


class DailyPrayerTimesView(APIView):
    """Prayer times for a coordinate. Public — usable before signing up."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"

    @extend_schema(parameters=[
        OpenApiParameter("latitude", float, required=True),
        OpenApiParameter("longitude", float, required=True),
        OpenApiParameter("date", str, description="YYYY-MM-DD, defaults to today"),
        OpenApiParameter("timezone", str, description="IANA name, defaults to the server timezone"),
    ])
    def get(self, request):
        provider = get_prayer_time_provider()
        result = provider.get_daily_times(
            latitude=get_float(request.query_params, "latitude", minimum=-90, maximum=90),
            longitude=get_float(request.query_params, "longitude", minimum=-180, maximum=180),
            date=get_date(request.query_params, "date", default=django_timezone.localdate()),
            timezone=request.query_params.get("timezone") or settings.TIME_ZONE,
        )
        return Response(result.__dict__)


class QiblaView(APIView):
    """Great-circle bearing from a coordinate to the Kaaba. Public."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"

    @extend_schema(parameters=[
        OpenApiParameter("latitude", float, required=True),
        OpenApiParameter("longitude", float, required=True),
    ])
    def get(self, request):
        latitude = math.radians(
            get_float(request.query_params, "latitude", minimum=-90, maximum=90)
        )
        longitude = math.radians(
            get_float(request.query_params, "longitude", minimum=-180, maximum=180)
        )
        kaaba_latitude = math.radians(KAABA_LATITUDE)
        kaaba_longitude = math.radians(KAABA_LONGITUDE)
        delta = kaaba_longitude - longitude
        x = math.sin(delta)
        y = math.cos(latitude) * math.tan(kaaba_latitude) - math.sin(latitude) * math.cos(delta)
        bearing = (math.degrees(math.atan2(x, y)) + 360) % 360
        return Response(
            {
                "bearing": round(bearing, 2),
                "reference": "true_north",
                "kaaba": {"latitude": KAABA_LATITUDE, "longitude": KAABA_LONGITUDE},
            }
        )
