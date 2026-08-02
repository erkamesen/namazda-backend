from __future__ import annotations

from rest_framework import serializers

from apps.checkins.models import CheckIn
from apps.mosques.serializers import MosqueSerializer
from apps.users.serializers import UserSerializer


class CheckInCreateSerializer(serializers.Serializer):
    mosque_id = serializers.UUIDField()
    prayer_type = serializers.ChoiceField(choices=CheckIn.PrayerType.choices, default=CheckIn.PrayerType.UNSPECIFIED)
    checked_in_at = serializers.DateTimeField()
    latitude = serializers.FloatField(required=False)
    longitude = serializers.FloatField(required=False)
    visibility = serializers.ChoiceField(choices=CheckIn.Visibility.choices, default=CheckIn.Visibility.GROUPS)
    source = serializers.ChoiceField(choices=CheckIn.Source.choices, default=CheckIn.Source.GPS)
    note = serializers.CharField(required=False, allow_blank=True, max_length=280)


class CheckInSerializer(serializers.ModelSerializer):
    mosque = MosqueSerializer(read_only=True)

    class Meta:
        model = CheckIn
        fields = (
            "id",
            "mosque",
            "prayer_type",
            "checked_in_at",
            "verification_status",
            "distance_to_mosque_meters",
            "visibility",
            "source",
            "note",
        )


class FeedSerializer(serializers.ModelSerializer):
    type = serializers.CharField(default="mosque_checkin")
    user = UserSerializer(read_only=True)
    mosque = MosqueSerializer(read_only=True)
    occurred_at = serializers.DateTimeField(source="checked_in_at")
    relative_visibility = serializers.CharField(default="group")

    class Meta:
        model = CheckIn
        fields = (
            "id",
            "type",
            "user",
            "mosque",
            "prayer_type",
            "occurred_at",
            "relative_visibility",
        )
