from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.checkins.models import CheckIn
from apps.common.exceptions import DomainError
from apps.common.utils import haversine_meters


class CheckInService:
    @staticmethod
    @transaction.atomic
    def create_checkin(*, user, mosque, prayer_type, checked_in_at, latitude=None, longitude=None, visibility="groups", source="gps", note="", idempotency_key=""):
        """Create a mosque check-in with duplicate and distance validation."""
        if idempotency_key:
            existing = CheckIn.objects.filter(user=user, idempotency_key=idempotency_key).first()
            if existing:
                return existing

        duplicate_window = timezone.now() - timedelta(minutes=settings.CHECKIN_DUPLICATE_WINDOW_MINUTES)
        duplicate = CheckIn.objects.filter(
            user=user,
            mosque=mosque,
            prayer_type=prayer_type,
            checked_in_at__gte=duplicate_window,
            is_deleted=False,
        ).exists()
        if duplicate:
            raise DomainError("duplicate_checkin", "Aynı cami için kısa süre içinde tekrar check-in yapılamaz.")

        if latitude is None or longitude is None:
            status = CheckIn.VerificationStatus.UNVERIFIED
            distance = 0
        else:
            distance = haversine_meters(latitude, longitude, mosque.latitude, mosque.longitude)
            if distance > settings.CHECKIN_MAX_DISTANCE_METERS:
                raise DomainError(
                    "checkin_too_far",
                    "Bu camide check-in yapabilmek için camiye daha yakın olmalısınız.",
                    {
                        "distance_meters": distance,
                        "allowed_distance_meters": settings.CHECKIN_MAX_DISTANCE_METERS,
                    },
                )
            status = CheckIn.VerificationStatus.VERIFIED

        return CheckIn.objects.create(
            user=user,
            mosque=mosque,
            prayer_type=prayer_type,
            checked_in_at=checked_in_at,
            latitude=latitude,
            longitude=longitude,
            distance_to_mosque_meters=distance,
            verification_status=status,
            visibility=visibility,
            source=source,
            note=note,
            idempotency_key=idempotency_key,
        )
