from __future__ import annotations

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.common.exceptions import DomainError
from apps.groups.models import GroupMembership
from apps.invitations.models import PrayerInvitation, PrayerInvitationRecipient
from apps.notifications.models import Notification


class PrayerInvitationService:
    @staticmethod
    @transaction.atomic
    def create_invitation(*, sender, group, mosque, recipient_ids, prayer_type="", scheduled_for=None, message=""):
        """Create a prayer invitation scoped to one active private group."""
        if not sender.privacy_settings.allow_prayer_invitations:
            raise DomainError("prayer_invitations_disabled", "Namaz davetleri kullanıcı tarafından kapatılmış.")
        if not GroupMembership.objects.filter(group=group, user=sender, status=GroupMembership.Status.ACTIVE).exists():
            raise DomainError("not_group_member", "Gönderici bu grubun aktif üyesi değil.")
        active_members = set(
            GroupMembership.objects.filter(group=group, status=GroupMembership.Status.ACTIVE).values_list("user_id", flat=True)
        )
        recipient_ids = set(recipient_ids)
        if sender.id in recipient_ids:
            raise DomainError("sender_cannot_be_recipient", "Gönderen kişi alıcı olamaz.")
        if not recipient_ids.issubset(active_members):
            raise DomainError("invalid_recipients", "Alıcılar grubun aktif üyeleri olmalıdır.")
        invitation = PrayerInvitation.objects.create(
            sender=sender,
            group=group,
            mosque=mosque,
            prayer_type=prayer_type,
            scheduled_for=scheduled_for,
            message=message,
            expires_at=(scheduled_for or timezone.now()) + timedelta(hours=6),
        )
        recipients = [
            PrayerInvitationRecipient(invitation=invitation, recipient_id=recipient_id)
            for recipient_id in recipient_ids
        ]
        PrayerInvitationRecipient.objects.bulk_create(recipients)
        Notification.objects.bulk_create(
            [
                Notification(
                    user_id=recipient_id,
                    type=Notification.Type.PRAYER_INVITATION,
                    title="Yeni namaz daveti",
                    body=f"{sender.display_name} sizi {group.name} grubunda bir camiye davet etti.",
                    data={"invitation_id": str(invitation.id)},
                )
                for recipient_id in recipient_ids
            ]
        )
        return invitation

    @staticmethod
    @transaction.atomic
    def respond(*, recipient, invitation: PrayerInvitation, response: str):
        """Update one invitation recipient response and notify the sender."""
        if invitation.expires_at <= timezone.now():
            raise DomainError("invitation_expired", "Süresi geçmiş davetlere yanıt verilemez.")
        target = PrayerInvitationRecipient.objects.select_for_update().get(invitation=invitation, recipient=recipient)
        target.response = response
        target.responded_at = timezone.now()
        target.save(update_fields=["response", "responded_at", "updated_at"])
        Notification.objects.create(
            user=invitation.sender,
            type=Notification.Type.INVITATION_RESPONSE,
            title="Davet yanıtlandı",
            body=f"{recipient.display_name} davetinize yanıt verdi.",
            data={"invitation_id": str(invitation.id), "response": response},
        )
        return target
