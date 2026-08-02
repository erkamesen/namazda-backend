from __future__ import annotations

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.users.models import User, UserPrivacySettings


@receiver(post_save, sender=User)
def ensure_privacy_settings(sender, instance: User, created: bool, **kwargs) -> None:
    """Guarantee every user has privacy settings.

    ``UserManager._create_user`` creates them, but any other path does not —
    ``get_or_create``, the admin, ``loaddata``, seed commands, bulk imports.
    Several services read ``user.privacy_settings`` unconditionally
    (group joins, prayer invitations, the feed query), so a user without them
    raises ``RelatedObjectDoesNotExist`` at request time.
    """
    if not created:
        return
    UserPrivacySettings.objects.get_or_create(user=instance)
