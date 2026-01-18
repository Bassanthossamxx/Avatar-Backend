from django.contrib import admin
from .models import Voice, Avatar, Context, BusinessAvatarConfig, HeyGenConfig


@admin.register(Voice)
class VoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "language", "gender", "uuid_heygen", "created_at")
    search_fields = ("name", "uuid_heygen", "language")
    list_filter = ("language", "gender")


@admin.register(Avatar)
class AvatarAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "uuid_heygen", "created_at")
    search_fields = ("name", "uuid_heygen")


@admin.register(Context)
class ContextAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "business", "uuid_heygen", "created_at")
    search_fields = ("title", "uuid_heygen", "business__name_en")
    list_filter = ("business",)

    def has_delete_permission(self, request, obj=None):
        # Allow deleting contexts from admin (superuser only).
        return bool(getattr(request.user, "is_superuser", False))


@admin.register(BusinessAvatarConfig)
class BusinessAvatarConfigAdmin(admin.ModelAdmin):
    list_display = ("id", "business", "avatar", "voice", "updated_at")
    search_fields = ("business__name_en", "avatar__name", "voice__name")
    list_filter = ("avatar", "voice")


@admin.register(HeyGenConfig)
class HeyGenConfigAdmin(admin.ModelAdmin):
    list_display = ("id", "api_key", "updated_at")

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        # Only one record allowed
        return not HeyGenConfig.objects.exists()

