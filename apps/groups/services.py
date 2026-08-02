from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Exists, OuterRef, Q, QuerySet
from django.utils import timezone

from apps.checkins.models import CheckIn
from apps.common.exceptions import DomainError
from apps.common.utils import generate_invite_code
from apps.groups.models import Group, GroupMembership


class GroupService:
    @staticmethod
    @transaction.atomic
    def create_group(*, owner, name: str, description: str = "", avatar_url: str = "", member_limit: int | None = None) -> Group:
        """Create a private group and the owner's membership in one transaction."""
        group = Group.objects.create(
            owner=owner,
            name=name,
            description=description,
            avatar_url=avatar_url,
            member_limit=member_limit or settings.GROUP_DEFAULT_MEMBER_LIMIT,
            invite_code_expires_at=timezone.now() + timedelta(days=settings.INVITE_CODE_EXPIRY_DAYS),
        )
        GroupMembership.objects.create(
            group=group,
            user=owner,
            role=GroupMembership.Role.OWNER,
            status=GroupMembership.Status.ACTIVE,
            joined_at=timezone.now(),
        )
        return group

    @staticmethod
    @transaction.atomic
    def join_with_invite_code(*, user, invite_code: str) -> GroupMembership:
        """Join a group through a still-valid invite code."""
        group = Group.objects.select_for_update().filter(invite_code=invite_code, is_active=True).first()
        if not group or group.invite_code_expires_at <= timezone.now():
            raise DomainError("invalid_invite_code", "Davet kodu geçersiz veya süresi dolmuş.")
        if not user.privacy_settings.allow_group_invitations:
            raise DomainError("group_invitations_disabled", "Grup davetleri kullanıcı tarafından kapatılmış.")
        active_count = group.memberships.filter(status=GroupMembership.Status.ACTIVE).count()
        if active_count >= group.member_limit:
            raise DomainError("group_member_limit_reached", "Grup üye limiti dolu.")
        membership, created = GroupMembership.objects.get_or_create(
            group=group,
            user=user,
            defaults={
                "role": GroupMembership.Role.MEMBER,
                "status": GroupMembership.Status.ACTIVE,
                "joined_at": timezone.now(),
            },
        )
        if not created and membership.status == GroupMembership.Status.ACTIVE:
            raise DomainError("already_member", "Kullanıcı zaten grubun aktif üyesi.")
        if not created:
            membership.status = GroupMembership.Status.ACTIVE
            membership.role = GroupMembership.Role.MEMBER
            membership.joined_at = timezone.now()
            membership.save(update_fields=["status", "role", "joined_at", "updated_at"])
        return membership

    @staticmethod
    @transaction.atomic
    def remove_member(*, actor, group: Group, target_user_id):
        membership = GroupMembership.objects.select_for_update().get(group=group, user_id=target_user_id)
        actor_membership = GroupMembership.objects.get(group=group, user=actor, status=GroupMembership.Status.ACTIVE)
        if actor_membership.role not in (GroupMembership.Role.OWNER, GroupMembership.Role.ADMIN):
            raise DomainError("forbidden", "Bu işlem için yetkiniz yok.")
        if membership.role == GroupMembership.Role.OWNER:
            raise DomainError("cannot_remove_owner", "Grup sahibi çıkarılamaz.")
        membership.status = GroupMembership.Status.REMOVED
        membership.save(update_fields=["status", "updated_at"])
        return membership

    @staticmethod
    @transaction.atomic
    def leave_group(*, user, group: Group):
        membership = GroupMembership.objects.select_for_update().get(group=group, user=user, status=GroupMembership.Status.ACTIVE)
        if membership.role == GroupMembership.Role.OWNER:
            raise DomainError("owner_cannot_leave", "Sahiplik devredilmeden owner gruptan ayrılamaz.")
        membership.status = GroupMembership.Status.LEFT
        membership.save(update_fields=["status", "updated_at"])
        return membership

    @staticmethod
    @transaction.atomic
    def transfer_ownership(*, actor, group: Group, new_owner_id):
        actor_membership = GroupMembership.objects.select_for_update().get(group=group, user=actor)
        if actor_membership.role != GroupMembership.Role.OWNER:
            raise DomainError("forbidden", "Sadece owner sahiplik devredebilir.")
        new_owner_membership = GroupMembership.objects.select_for_update().get(
            group=group,
            user_id=new_owner_id,
            status=GroupMembership.Status.ACTIVE,
        )
        actor_membership.role = GroupMembership.Role.ADMIN
        actor_membership.save(update_fields=["role", "updated_at"])
        new_owner_membership.role = GroupMembership.Role.OWNER
        new_owner_membership.save(update_fields=["role", "updated_at"])
        group.owner_id = new_owner_id
        group.save(update_fields=["owner", "updated_at"])
        return group

    @staticmethod
    def regenerate_invite_code(*, actor, group: Group) -> Group:
        membership = GroupMembership.objects.get(group=group, user=actor, status=GroupMembership.Status.ACTIVE)
        if membership.role not in (GroupMembership.Role.OWNER, GroupMembership.Role.ADMIN):
            raise DomainError("forbidden", "Davet kodu yenileme yetkiniz yok.")
        group.invite_code = generate_invite_code()
        group.invite_code_expires_at = timezone.now() + timedelta(days=settings.INVITE_CODE_EXPIRY_DAYS)
        group.save(update_fields=["invite_code", "invite_code_expires_at", "updated_at"])
        return group


class FeedService:
    @staticmethod
    def get_user_feed(user) -> QuerySet[CheckIn]:
        """Return deduplicated check-ins from the user's active private groups."""
        active_group_ids = GroupMembership.objects.filter(
            user=user,
            status=GroupMembership.Status.ACTIVE,
        ).values("group_id")
        shared_memberships = GroupMembership.objects.filter(
            group_id__in=active_group_ids,
            status=GroupMembership.Status.ACTIVE,
            user=OuterRef("user"),
        )
        return (
            CheckIn.objects.filter(
                visibility=CheckIn.Visibility.GROUPS,
                is_deleted=False,
                user__privacy_settings__show_last_mosque_to_groups=True,
            )
            .annotate(has_shared_group=Exists(shared_memberships))
            .filter(Q(user=user) | Q(has_shared_group=True))
            .select_related("user", "mosque", "user__privacy_settings")
            .order_by("-checked_in_at")
            .distinct()
        )
