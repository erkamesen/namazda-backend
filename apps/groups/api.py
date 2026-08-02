from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.groups.models import Group, GroupMembership
from apps.groups.serializers import GroupJoinSerializer, GroupMembershipSerializer, GroupSerializer
from apps.groups.services import GroupService


class GroupViewSet(viewsets.ModelViewSet):
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Group.objects.filter(memberships__user=self.request.user, memberships__status=GroupMembership.Status.ACTIVE).distinct()

    def perform_create(self, serializer):
        self.created_group = GroupService.create_group(owner=self.request.user, **serializer.validated_data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group = GroupService.create_group(owner=request.user, **serializer.validated_data)
        return Response(self.get_serializer(group).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="members")
    def members(self, request, pk=None):
        group = self.get_object()
        memberships = group.memberships.filter(status=GroupMembership.Status.ACTIVE).select_related("user")
        return Response(GroupMembershipSerializer(memberships, many=True).data)

    @action(detail=True, methods=["post"], url_path="leave")
    def leave(self, request, pk=None):
        GroupService.leave_group(user=request.user, group=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="transfer-ownership")
    def transfer_ownership(self, request, pk=None):
        group = GroupService.transfer_ownership(
            actor=request.user,
            group=self.get_object(),
            new_owner_id=request.data["user_id"],
        )
        return Response(self.get_serializer(group).data)

    @action(detail=True, methods=["post"], url_path="regenerate-invite-code")
    def regenerate_invite_code(self, request, pk=None):
        group = GroupService.regenerate_invite_code(actor=request.user, group=self.get_object())
        return Response(self.get_serializer(group).data)


class GroupMembershipViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def destroy(self, request, pk=None):
        membership = get_object_or_404(GroupMembership, pk=pk)
        GroupService.remove_member(actor=request.user, group=membership.group, target_user_id=membership.user_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GroupJoinView(APIView):
    throttle_scope = "invite_code"

    def post(self, request):
        serializer = GroupJoinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = GroupService.join_with_invite_code(user=request.user, invite_code=serializer.validated_data["invite_code"])
        return Response(GroupMembershipSerializer(membership).data, status=status.HTTP_201_CREATED)
