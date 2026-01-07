from django.contrib import admin
from .models import BusinessAdmin, AdminSession


@admin.register(BusinessAdmin)
class BusinessAdminAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "email", "business", "role", "is_active", "created_at")
    search_fields = ("full_name", "email", "business__name_en")
    list_filter = ("role", "is_active", "business")


@admin.register(AdminSession)
class AdminSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "admin", "device_id", "ip_address", "is_active", "last_used", "created_at")
    search_fields = ("admin__email", "device_id", "token")
    list_filter = ("is_active",)
