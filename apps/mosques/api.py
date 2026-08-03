from __future__ import annotations

import math

from django.conf import settings
from django.db.models import Q, QuerySet
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import decorators, permissions, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.common.params import get_float, get_int
from apps.common.utils import haversine_meters
from apps.mosques.models import Mosque
from apps.mosques.serializers import MosqueSerializer

MAX_NEARBY_RADIUS_METERS = 50_000


def _spatial_backend_available() -> bool:
    return settings.DATABASES["default"]["ENGINE"].endswith("postgis")


class MosqueViewSet(viewsets.ReadOnlyModelViewSet):
    """Mosque directory.

    Read-only and public: finding the nearest mosque is one of the features that
    works before anyone signs up, so no endpoint here requires a token.
    """

    serializer_class = MosqueSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"
    search_fields = ("name", "city", "district", "slug")

    def get_queryset(self) -> QuerySet[Mosque]:
        return Mosque.objects.filter(is_active=True).order_by("name")

    @extend_schema(parameters=[
        OpenApiParameter("latitude", float, required=True),
        OpenApiParameter("longitude", float, required=True),
        OpenApiParameter("radius", int),
        OpenApiParameter("limit", int),
    ])
    @decorators.action(detail=False, methods=["get"], url_path="nearby")
    def nearby(self, request):
        latitude = get_float(request.query_params, "latitude", minimum=-90, maximum=90)
        longitude = get_float(request.query_params, "longitude", minimum=-180, maximum=180)
        radius = get_int(
            request.query_params,
            "radius",
            default=5000,
            minimum=1,
            maximum=MAX_NEARBY_RADIUS_METERS,
        )
        limit = get_int(request.query_params, "limit", default=20, minimum=1, maximum=50)

        finder = self._nearby_spatial if _spatial_backend_available() else self._nearby_python
        mosques = finder(latitude, longitude, radius, limit)
        return Response(MosqueSerializer(mosques, many=True).data)

    def _nearby_spatial(self, latitude: float, longitude: float, radius: int, limit: int):
        """PostGIS path: the database does the filtering, sorting and limiting."""
        from django.contrib.gis.db.models.functions import Distance
        from django.contrib.gis.geos import Point
        from django.contrib.gis.measure import D

        point = Point(longitude, latitude, srid=4326)
        queryset = (
            self.get_queryset()
            .filter(location__isnull=False, location__distance_lte=(point, D(m=radius)))
            .annotate(distance=Distance("location", point))
            .order_by("distance")[:limit]
        )
        mosques = list(queryset)
        for mosque in mosques:
            mosque.distance_meters = int(mosque.distance.m)
        return mosques

    def _nearby_python(self, latitude: float, longitude: float, radius: int, limit: int):
        """Fallback for non-spatial databases (the sqlite test settings).

        A bounding box narrows the candidates before the haversine pass so the
        result does not depend on how many rows happen to be scanned.
        """
        latitude_delta = radius / 111_320
        # Guard against a division blow-up next to the poles.
        longitude_delta = radius / max(111_320 * abs(math.cos(math.radians(latitude))), 1)
        candidates = self.get_queryset().filter(
            Q(latitude__gte=latitude - latitude_delta, latitude__lte=latitude + latitude_delta)
            & Q(
                longitude__gte=longitude - longitude_delta,
                longitude__lte=longitude + longitude_delta,
            )
        )
        mosques = []
        for mosque in candidates:
            distance = haversine_meters(latitude, longitude, mosque.latitude, mosque.longitude)
            if distance <= radius:
                mosque.distance_meters = distance
                mosques.append(mosque)
        mosques.sort(key=lambda item: item.distance_meters)
        return mosques[:limit]

    @extend_schema(parameters=[OpenApiParameter("search", str)])
    @decorators.action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        return Response(MosqueSerializer(queryset[:20], many=True).data)
