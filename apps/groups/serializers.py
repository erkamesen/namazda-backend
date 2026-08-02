from __future__ import annotations

from rest_framework import serializers

from apps.groups.models import Group, GroupMembership
from apps.users.serializers import UserSerializer


class GroupSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)

    class Meta:
        model = Group
        fields = (
            "id",
            "name",
            "description",
            "avatar_url",
            "owner",
            "invite_code",
            "invite_code_expires_at",
            "member_limit",
            "is_active",
        )
        read_only_fields = ("invite_code", "invite_code_expires_at", "owner", "is_active")


class GroupMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = GroupMembership
        fields = ("id", "group", "user", "role", "status", "joined_at")
        read_only_fields = fields


class GroupJoinSerializer(serializers.Serializer):
    invite_code = serializers.CharField(max_length=32)
