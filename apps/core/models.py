from django.conf import settings
from django.db import models


def superuser_profile_upload_to(instance, filename):
    return f"superuser_profiles/{instance.user_id}/{filename}"


class SuperuserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="superuser_profile",
    )
    profile_image = models.ImageField(
        upload_to=superuser_profile_upload_to,
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "superuser_profiles"

    def __str__(self):
        return f"SuperuserProfile({self.user_id})"