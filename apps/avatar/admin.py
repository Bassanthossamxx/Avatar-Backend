from django.contrib import admin
from .models import Voice, Avatar, Context, BusinessAvatarConfig


@admin.register(Voice)
class VoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "language", "gender", "uuid_heygen", "created_at")
    search_fields = ("name", "uuid_heygen", "language")
    list_filter = ("language", "gender")


@admin.register(Avatar)
class AvatarAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "default_voice", "uuid_heygen", "created_at")
    search_fields = ("name", "uuid_heygen")


@admin.register(Context)
class ContextAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "business", "uuid_heygen", "created_at")
    search_fields = ("title", "uuid_heygen", "business__name_en")
    list_filter = ("business",)


@admin.register(BusinessAvatarConfig)
class BusinessAvatarConfigAdmin(admin.ModelAdmin):
    list_display = ("id", "business", "avatar", "voice", "context", "updated_at")
    search_fields = ("business__name_en", "avatar__name", "voice__name")
    list_filter = ("avatar", "voice", "context")
