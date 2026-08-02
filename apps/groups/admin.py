from django.contrib import admin

from apps.groups.models import Group, GroupMembership


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "invite_code", "member_limit", "is_active", "created_at")
    search_fields = ("name", "owner__email", "invite_code")
    list_filter = ("is_active", "created_at")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ("group", "user", "role", "status", "joined_at")
    search_fields = ("group__name", "user__email", "user__display_name")
    list_filter = ("role", "status")
