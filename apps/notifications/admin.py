from django.contrib import admin

from apps.notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "type", "title", "read_at", "created_at")
    search_fields = ("user__email", "title", "body")
    list_filter = ("type", "read_at")
    readonly_fields = ("created_at", "updated_at")
