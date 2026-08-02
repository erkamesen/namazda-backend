from __future__ import annotations

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.pagination import DefaultCursorPagination
from apps.checkins.models import CheckIn
from apps.checkins.serializers import CheckInCreateSerializer, CheckInSerializer, FeedSerializer
from apps.checkins.services import CheckInService
from apps.groups.services import FeedService
from apps.mosques.models import Mosque


class CheckInViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = CheckInSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            CheckIn.objects.filter(user=self.request.user, is_deleted=False)
            .select_related("mosque")
            .order_by("-checked_in_at")
        )

    def create(self, request, *args, **kwargs):
        serializer = CheckInCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mosque = get_object_or_404(Mosque, id=serializer.validated_data["mosque_id"], is_active=True)
        checkin = CheckInService.create_checkin(
            user=request.user,
            mosque=mosque,
            prayer_type=serializer.validated_data["prayer_type"],
            checked_in_at=serializer.validated_data.get("checked_in_at", timezone.now()),
            latitude=serializer.validated_data.get("latitude"),
            longitude=serializer.validated_data.get("longitude"),
            visibility=serializer.validated_data["visibility"],
            source=serializer.validated_data["source"],
            note=serializer.validated_data.get("note", ""),
            idempotency_key=request.headers.get("Idempotency-Key", ""),
        )
        return Response(CheckInSerializer(checkin).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save(update_fields=["is_deleted", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        queryset = CheckIn.objects.filter(user=request.user, is_deleted=False).select_related("mosque")
        return Response(CheckInSerializer(queryset, many=True).data)


class FeedView(APIView):
    pagination_class = DefaultCursorPagination

    def get(self, request):
        queryset = FeedService.get_user_feed(request.user)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        if page is not None:
            return paginator.get_paginated_response(FeedSerializer(page, many=True).data)
        return Response(FeedSerializer(queryset, many=True).data)
