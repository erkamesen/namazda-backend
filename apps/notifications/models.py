from __future__ import annotations

from django.db import models

from apps.common.models import BaseModel


class Notification(BaseModel):
    class Type(models.TextChoices):
        GROUP_INVITATION = "group_invitation", "Group invitation"
        GROUP_MEMBER_JOINED = "group_member_joined", "Group member joined"
        PRAYER_INVITATION = "prayer_invitation", "Prayer invitation"
        INVITATION_RESPONSE = "invitation_response", "Invitation response"
        CHECKIN_ACTIVITY = "checkin_activity", "Check-in activity"
        SYSTEM = "system", "System"

    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="notifications")
    type = models.CharField(max_length=32, choices=Type.choices)
    title = models.CharField(max_length=140)
    body = models.CharField(max_length=280)
    data = models.JSONField(default=dict, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
