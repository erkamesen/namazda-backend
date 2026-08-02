from django.contrib import admin

from apps.checkins.models import CheckIn


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ("user", "mosque", "prayer_type", "verification_status", "checked_in_at", "is_deleted")
    search_fields = ("user__email", "mosque__name", "note")
    list_filter = ("verification_status", "visibility", "source", "is_deleted")
    readonly_fields = ("created_at", "updated_at", "distance_to_mosque_meters")
    date_hierarchy = "checked_in_at"
