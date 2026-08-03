from __future__ import annotations

from datetime import timedelta

from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.checkins.models import CheckIn


class TodayStatsView(APIView):
    """Anonymous, aggregate counters — no per-user data, so no token needed."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"

    def get(self, request):
        today = timezone.localdate()
        queryset = CheckIn.objects.filter(checked_in_at__date=today, is_deleted=False)
        total_checkins = queryset.count()
        unique_mosques = queryset.values("mosque_id").distinct().count()
        active_users = queryset.values("user_id").distinct().count()
        estimated_currently_at_mosque = queryset.filter(
            checked_in_at__gte=timezone.now() - timedelta(hours=2)
        ).count()
        return Response(
            {
                "date": str(today),
                "total_checkins": total_checkins,
                "unique_mosques": unique_mosques,
                "active_users": active_users,
                "estimated_currently_at_mosque": estimated_currently_at_mosque,
            }
        )
