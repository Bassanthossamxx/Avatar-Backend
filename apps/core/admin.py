from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.admin.sites import NotRegistered

from .models import SuperuserProfile

User = get_user_model()


@admin.action(description="Promote selected users to superuser")
def promote_to_superuser(modeladmin, request, queryset):
    queryset.update(is_superuser=True, is_staff=True, is_active=True)


@admin.action(description="Revoke superuser access")
def revoke_superuser(modeladmin, request, queryset):
    queryset.update(is_superuser=False)


class UserAdmin(BaseUserAdmin):
    actions = [promote_to_superuser, revoke_superuser]
    list_display = (
        "username",
        "email",
        "is_superuser",
        "is_staff",
        "is_active",
        "last_login",
        "date_joined",
    )
    list_filter = ("is_superuser", "is_staff", "is_active")
    search_fields = ("username", "email")


try:
    admin.site.unregister(User)
except NotRegistered:
    pass

admin.site.register(User, UserAdmin)


@admin.register(SuperuserProfile)
class SuperuserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "profile_image", "updated_at")
    search_fields = ("user__username", "user__email")
