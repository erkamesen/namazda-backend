from __future__ import annotations

from django.db import models

from apps.common.models import BaseModel


class PrayerInvitation(BaseModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CLOSED = "closed", "Closed"
        EXPIRED = "expired", "Expired"

    sender = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="sent_prayer_invitations")
    group = models.ForeignKey("groups.Group", on_delete=models.CASCADE, related_name="prayer_invitations")
    mosque = models.ForeignKey("mosques.Mosque", on_delete=models.PROTECT, related_name="prayer_invitations")
    prayer_type = models.CharField(max_length=16, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    message = models.CharField(max_length=280, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    expires_at = models.DateTimeField()


class PrayerInvitationRecipient(BaseModel):
    class Response(models.TextChoices):
        PENDING = "pending", "Pending"
        GOING = "going", "Going"
        MAYBE = "maybe", "Maybe"
        DECLINED = "declined", "Declined"

    invitation = models.ForeignKey(PrayerInvitation, on_delete=models.CASCADE, related_name="recipients")
    recipient = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="prayer_invitation_recipients")
    response = models.CharField(max_length=16, choices=Response.choices, default=Response.PENDING)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=("recipient", "response"))]
        constraints = [
            models.UniqueConstraint(fields=("invitation", "recipient"), name="invitation_one_recipient_once"),
        ]
