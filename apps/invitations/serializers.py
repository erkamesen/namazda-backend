from __future__ import annotations

from rest_framework import serializers

from apps.invitations.models import PrayerInvitation, PrayerInvitationRecipient


class PrayerInvitationCreateSerializer(serializers.Serializer):
    group_id = serializers.UUIDField()
    mosque_id = serializers.UUIDField()
    prayer_type = serializers.CharField(required=False, allow_blank=True)
    scheduled_for = serializers.DateTimeField(required=False)
    message = serializers.CharField(required=False, allow_blank=True, max_length=280)
    recipient_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=False)


class PrayerInvitationRecipientSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrayerInvitationRecipient
        fields = ("id", "recipient", "response", "responded_at")


class PrayerInvitationSerializer(serializers.ModelSerializer):
    recipients = PrayerInvitationRecipientSerializer(many=True, read_only=True)

    class Meta:
        model = PrayerInvitation
        fields = (
            "id",
            "sender",
            "group",
            "mosque",
            "prayer_type",
            "scheduled_for",
            "message",
            "status",
            "expires_at",
            "recipients",
        )
