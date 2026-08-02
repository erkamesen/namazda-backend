from django.contrib import admin

from apps.invitations.models import PrayerInvitation, PrayerInvitationRecipient


@admin.register(PrayerInvitation)
class PrayerInvitationAdmin(admin.ModelAdmin):
    list_display = ("sender", "group", "mosque", "scheduled_for", "status", "expires_at")
    search_fields = ("sender__email", "group__name", "mosque__name")
    list_filter = ("status", "scheduled_for")


@admin.register(PrayerInvitationRecipient)
class PrayerInvitationRecipientAdmin(admin.ModelAdmin):
    list_display = ("invitation", "recipient", "response", "responded_at")
    search_fields = ("recipient__email",)
    list_filter = ("response",)
