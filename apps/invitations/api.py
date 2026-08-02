from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.groups.models import Group
from apps.invitations.models import PrayerInvitation
from apps.invitations.serializers import (
    PrayerInvitationCreateSerializer,
    PrayerInvitationRecipientSerializer,
    PrayerInvitationSerializer,
)
from apps.invitations.services import PrayerInvitationService
from apps.mosques.models import Mosque


class PrayerInvitationViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = PrayerInvitationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PrayerInvitation.objects.filter(recipients__recipient=self.request.user).prefetch_related("recipients").distinct()

    def create(self, request, *args, **kwargs):
        serializer = PrayerInvitationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = PrayerInvitationService.create_invitation(
            sender=request.user,
            group=get_object_or_404(Group, id=serializer.validated_data["group_id"]),
            mosque=get_object_or_404(Mosque, id=serializer.validated_data["mosque_id"]),
            recipient_ids=serializer.validated_data["recipient_ids"],
            prayer_type=serializer.validated_data.get("prayer_type", ""),
            scheduled_for=serializer.validated_data.get("scheduled_for"),
            message=serializer.validated_data.get("message", ""),
        )
        return Response(PrayerInvitationSerializer(invitation).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def respond(self, request, pk=None):
        invitation = self.get_object()
        recipient = PrayerInvitationService.respond(
            recipient=request.user,
            invitation=invitation,
            response=request.data["response"],
        )
        return Response(PrayerInvitationRecipientSerializer(recipient).data)
