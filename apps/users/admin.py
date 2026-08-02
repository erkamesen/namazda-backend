from django.contrib import admin

from apps.users.models import User, UserPrivacySettings


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "display_name", "city", "is_active", "is_staff", "created_at")
    search_fields = ("email", "display_name", "city")
    list_filter = ("is_active", "is_staff", "city", "created_at")
    readonly_fields = ("created_at", "updated_at", "last_login", "date_joined")
    date_hierarchy = "created_at"


@admin.register(UserPrivacySettings)
class UserPrivacySettingsAdmin(admin.ModelAdmin):
    list_display = ("user", "show_last_mosque_to_groups", "allow_prayer_invitations")
    search_fields = ("user__email", "user__display_name")
    list_filter = ("show_last_mosque_to_groups", "allow_prayer_invitations", "location_precision")
