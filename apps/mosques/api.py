from __future__ import annotations

from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import decorators, permissions, viewsets
from rest_framework.response import Response

from apps.common.utils import haversine_meters
from apps.mosques.models import Mosque
from apps.mosques.serializers import MosqueSerializer


class MosqueViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MosqueSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ("name", "city", "district", "slug")

    def get_queryset(self) -> QuerySet[Mosque]:
        return Mosque.objects.filter(is_active=True).order_by("name")

    @extend_schema(parameters=[
        OpenApiParameter("latitude", float),
        OpenApiParameter("longitude", float),
        OpenApiParameter("radius", int),
        OpenApiParameter("limit", int),
    ])
    @decorators.action(detail=False, methods=["get"], url_path="nearby")
    def nearby(self, request):
        latitude = float(request.query_params["latitude"])
        longitude = float(request.query_params["longitude"])
        radius = int(request.query_params.get("radius", 5000))
        limit = min(int(request.query_params.get("limit", 20)), 50)
        mosques = []
        for mosque in self.get_queryset()[:200]:
            distance = haversine_meters(latitude, longitude, mosque.latitude, mosque.longitude)
            if distance <= radius:
                mosque.distance_meters = distance
                mosques.append(mosque)
        mosques.sort(key=lambda item: item.distance_meters)
        return Response(MosqueSerializer(mosques[:limit], many=True).data)

    @decorators.action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        return Response(MosqueSerializer(queryset[:20], many=True).data)
