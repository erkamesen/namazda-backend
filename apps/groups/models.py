from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models import BaseModel
from apps.common.utils import generate_invite_code


class Group(BaseModel):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True)
    owner = models.ForeignKey("users.User", on_delete=models.PROTECT, related_name="owned_groups")
    invite_code = models.CharField(max_length=32, unique=True, default=generate_invite_code)
    invite_code_expires_at = models.DateTimeField()
    member_limit = models.PositiveIntegerField(default=settings.GROUP_DEFAULT_MEMBER_LIMIT)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.invite_code_expires_at:
            self.invite_code_expires_at = timezone.now() + timedelta(days=settings.INVITE_CODE_EXPIRY_DAYS)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class GroupMembership(BaseModel):
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"
        MEMBER = "member", "Member"

    class Status(models.TextChoices):
        INVITED = "invited", "Invited"
        ACTIVE = "active", "Active"
        LEFT = "left", "Left"
        REMOVED = "removed", "Removed"
        BLOCKED = "blocked", "Blocked"

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="group_memberships")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.MEMBER)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    joined_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=("group", "status")),
            models.Index(fields=("user", "status")),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=("group", "user"),
                # The literal, not Status.ACTIVE: the nested class is not in
                # scope inside Meta's body while the outer class is being built.
                condition=models.Q(status="active"),
                name="groups_one_active_membership_per_user",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.group_id}:{self.user_id}"
