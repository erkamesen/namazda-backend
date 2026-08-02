from __future__ import annotations

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower

from apps.common.models import BaseModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        UserPrivacySettings.objects.get_or_create(user=user)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra_fields)


class User(BaseModel, AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    display_name = models.CharField(max_length=150)
    avatar_url = models.URLField(blank=True)
    city = models.CharField(max_length=120, blank=True)
    country_code = models.CharField(max_length=2, blank=True)
    timezone = models.CharField(max_length=64, default="Europe/Istanbul")
    language = models.CharField(max_length=10, default="tr")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_active_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="users_email_ci_unique"),
        ]
        indexes = [models.Index(Lower("email"), name="users_email_lower_idx")]

    def __str__(self) -> str:
        return self.display_name or self.email


class UserPrivacySettings(BaseModel):
    class LocationPrecision(models.TextChoices):
        EXACT = "exact", "Exact"
        MOSQUE_ONLY = "mosque_only", "Mosque only"
        DISTRICT_ONLY = "district_only", "District only"
        HIDDEN = "hidden", "Hidden"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="privacy_settings")
    show_last_mosque_to_groups = models.BooleanField(default=True)
    show_activity_time_to_groups = models.BooleanField(default=True)
    allow_prayer_invitations = models.BooleanField(default=True)
    allow_group_invitations = models.BooleanField(default=True)
    location_precision = models.CharField(
        max_length=20,
        choices=LocationPrecision.choices,
        default=LocationPrecision.MOSQUE_ONLY,
    )

    def __str__(self) -> str:
        return f"Privacy<{self.user_id}>"
