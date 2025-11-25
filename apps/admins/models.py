from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from apps.business.models import Business


class BusinessAdmin(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
    ]

    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="admins"
    )
    full_name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='admin')
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'business_admins'

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    # Save hashed password
    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)


class AdminSession(models.Model):
    admin = models.ForeignKey(
        BusinessAdmin, on_delete=models.CASCADE, related_name="sessions"
    )
    token = models.CharField(max_length=500, unique=True)
    device_id = models.CharField(max_length=255)
    ip_address = models.CharField(max_length=100, blank=True)
    user_agent = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    last_used = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "admin_sessions"

    def __str__(self):
        return f"{self.admin.email} - {self.device_id}"
