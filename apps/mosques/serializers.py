from __future__ import annotations

from rest_framework import serializers

from apps.mosques.models import Mosque


class MosqueSerializer(serializers.ModelSerializer):
    distance_meters = serializers.IntegerField(read_only=True)

    class Meta:
        model = Mosque
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "latitude",
            "longitude",
            "country_code",
            "city",
            "district",
            "address",
            "is_verified",
            "is_historic",
            "timezone",
            "distance_meters",
        )
