from django.contrib import admin

from apps.mosques.models import Mosque


@admin.register(Mosque)
class MosqueAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "district", "is_active", "is_verified", "created_at")
    search_fields = ("name", "slug", "city", "district")
    list_filter = ("is_active", "is_verified", "city", "country_code")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
