from django.db import models
from django.utils import timezone
import uuid


def business_logo_upload_to(instance, filename):
    # Legacy helper kept for migration compatibility (0003_business_logo.py).
    return f"business_logos/{uuid.uuid4().hex}/{filename}"


class Category(models.TextChoices):
    FINANCE = 'finance', 'Finance'
    HEALTHCARE = 'healthcare', 'Healthcare'
    EDUCATION = 'education', 'Education'
    TECHNOLOGY = 'technology', 'Technology'
    RETAIL = 'retail', 'Retail'
    MANUFACTURING = 'manufacturing', 'Manufacturing'
    HOSPITALITY = 'hospitality', 'Hospitality'
    TRANSPORTATION = 'transportation', 'Transportation'
    REAL_ESTATE = 'real_estate', 'Real Estate'
    OTHER = 'other', 'Other'


class Method(models.TextChoices):
    CREDIT_CARD = 'credit_card', 'Credit Card'
    BANK_TRANSFER = 'bank_transfer', 'Bank Transfer'
    CASH = 'cash', 'Cash'


class Business(models.Model):  # tenant
    name_en = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255)
    legal_name_en = models.CharField(max_length=255, blank=True)
    legal_name_ar = models.CharField(max_length=255, blank=True)
    tax_number = models.CharField(max_length=100, blank=True)
    commercial_register_number = models.CharField(max_length=100, blank=True)
    domain_url = models.URLField(max_length=255, blank=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=50, choices=Category.choices, default=Category.OTHER)
    max_admins = models.PositiveIntegerField(default=1)

    # Store logo file contents directly in the database instead of filesystem
    logo_file_name = models.CharField(max_length=255, blank=True)
    logo_content = models.BinaryField(null=True, blank=True)
    logo_content_type = models.CharField(max_length=100, blank=True)
    logo_size_bytes = models.BigIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'businesses'
        ordering = ['name_en']

    def __str__(self):
        return self.name_en


class Client(models.Model): #Person we talk with
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255, blank=True)
    phone = models.CharField(max_length=50)

    business = models.ForeignKey(
        Business,
        related_name="clients",
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class BusinessPayment(models.Model):
    business = models.ForeignKey(Business, related_name='payments', on_delete=models.CASCADE)
    amount_paid = models.PositiveIntegerField(null=True, blank=True)
    payment_method = models.CharField(max_length=20, choices=Method.choices)
    payment_date = models.DateTimeField(default=timezone.now)
    note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'business_payments'
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.business.name_en} - {self.payment_method}"
