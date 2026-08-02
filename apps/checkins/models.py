from __future__ import annotations

from django.db import models

from apps.common.models import BaseModel


class CheckIn(BaseModel):
    class PrayerType(models.TextChoices):
        FAJR = "fajr", "Fajr"
        DHUHR = "dhuhr", "Dhuhr"
        ASR = "asr", "Asr"
        MAGHRIB = "maghrib", "Maghrib"
        ISHA = "isha", "Isha"
        JUMUAH = "jumuah", "Jumuah"
        OTHER = "other", "Other"
        UNSPECIFIED = "unspecified", "Unspecified"

    class VerificationStatus(models.TextChoices):
        VERIFIED = "verified", "Verified"
        UNVERIFIED = "unverified", "Unverified"
        REJECTED = "rejected", "Rejected"

    class Source(models.TextChoices):
        GPS = "gps", "GPS"
        MANUAL = "manual", "Manual"
        ADMIN = "admin", "Admin"
        IMPORTED = "imported", "Imported"

    class Visibility(models.TextChoices):
        GROUPS = "groups", "Groups"
        PRIVATE = "private", "Private"

    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="checkins")
    mosque = models.ForeignKey("mosques.Mosque", on_delete=models.PROTECT, related_name="checkins")
    prayer_type = models.CharField(max_length=16, choices=PrayerType.choices, default=PrayerType.UNSPECIFIED)
    checked_in_at = models.DateTimeField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    distance_to_mosque_meters = models.PositiveIntegerField(default=0)
    verification_status = models.CharField(max_length=16, choices=VerificationStatus.choices)
    visibility = models.CharField(max_length=16, choices=Visibility.choices, default=Visibility.GROUPS)
    source = models.CharField(max_length=16, choices=Source.choices, default=Source.GPS)
    note = models.CharField(max_length=280, blank=True)
    is_deleted = models.BooleanField(default=False)
    idempotency_key = models.CharField(max_length=128, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=("user", "checked_in_at")),
            models.Index(fields=("visibility", "checked_in_at")),
            models.Index(fields=("idempotency_key",), name="checkins_idempotency_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(distance_to_mosque_meters__gte=0),
                name="checkins_distance_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user_id}@{self.mosque_id}"
