from django.db import models
from apps.business.models import Business


class Voice(models.Model):
    """
    Voice model - Standalone, managed by AI Engineer only.
    Each voice can be marked as default.
    """
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]

    uuid_heygen = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    language = models.CharField(max_length=10)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'voices'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.language})"


class Avatar(models.Model):
    """
    Avatar model - Global, managed by AI Engineer only.
    Must have a default_voice selected from voices table.
    """
    uuid_heygen = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    preview_url = models.CharField(max_length=500, blank=True)
    default_voice = models.ForeignKey(
        Voice,
        on_delete=models.PROTECT,
        related_name='default_for_avatars'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'avatars'
        ordering = ['name']

    def __str__(self):
        return self.name


class Context(models.Model):
    """
    Context model - Business scoped, managed by AI Engineer only.
    One context per business.
    """
    uuid_heygen = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=255)
    business = models.OneToOneField(
        Business,
        related_name='context',
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'contexts'
        ordering = ['title']

    def __str__(self):
        return f"{self.title} ({self.business.name_en})"


class BusinessAvatarConfig(models.Model):
    """
    Business Avatar Configuration - Selection layer.
    - One config per business (OneToOne)
    - Avatar + Voice selected by dashboard (superuser)
    - Context is managed separately on the Business model.
    """
    business = models.OneToOneField(
        Business,
        related_name='avatar_config',
        on_delete=models.CASCADE
    )
    avatar = models.ForeignKey(
        Avatar,
        on_delete=models.PROTECT
    )
    voice = models.ForeignKey(
        Voice,
        on_delete=models.PROTECT
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'business_avatar_configs'

    def __str__(self):
        return f"Config for {self.business.name_en}"


class HeyGenConfig(models.Model):
    """
    HeyGen Configuration - Singleton.
    Stores the global API Key used for all businesses.
    """
    api_key = models.CharField(max_length=512)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'heygen_configs'
        verbose_name = "HeyGen Global Config"
        verbose_name_plural = "HeyGen Global Config"

    def save(self, *args, **kwargs):
        if not self.pk and HeyGenConfig.objects.exists():
            # Prevent more than one record
            return
        super().save(*args, **kwargs)

    def __str__(self):
        return "HeyGen Global Configuration"
