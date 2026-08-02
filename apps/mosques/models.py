from __future__ import annotations

from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
from django.db import models

from apps.common.models import BaseModel


class Mosque(BaseModel):
    class ExternalSource(models.TextChoices):
        MANUAL = "manual", "Manual"
        OPENSTREETMAP = "openstreetmap", "OpenStreetMap"
        GOOGLE = "google", "Google"
        MUNICIPALITY = "municipality", "Municipality"
        USER_SUBMISSION = "user_submission", "User submission"

    external_source = models.CharField(max_length=32, choices=ExternalSource.choices, default=ExternalSource.MANUAL)
    external_id = models.CharField(max_length=128, blank=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    alternative_names = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    location = gis_models.PointField(geography=True, null=True, blank=True, srid=4326)
    latitude = models.FloatField()
    longitude = models.FloatField()
    country_code = models.CharField(max_length=2)
    city = models.CharField(max_length=120)
    district = models.CharField(max_length=120, blank=True)
    address = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    is_historic = models.BooleanField(default=False)
    timezone = models.CharField(max_length=64, default="Europe/Istanbul")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("external_source", "external_id"),
                condition=~models.Q(external_id=""),
                name="mosques_source_external_id_unique",
            ),
        ]
        indexes = [
            models.Index(fields=("is_active", "city")),
        ]

    def save(self, *args, **kwargs):
        if self.location is None:
            self.location = Point(self.longitude, self.latitude, srid=4326)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name
