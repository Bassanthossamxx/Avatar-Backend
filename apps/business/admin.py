from django.contrib import admin
from .models import Business, Client, BusinessPayment


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("id", "name_en", "name_ar", "category", "country", "city", "created_at")
    search_fields = ("name_en", "name_ar", "domain_url")
    list_filter = ("category", "country")


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "business", "created_at")
    search_fields = ("name", "email", "phone", "business__name_en")
    list_filter = ("business",)


@admin.register(BusinessPayment)
class BusinessPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "business", "amount_paid", "payment_method", "payment_date", "created_at")
    search_fields = ("business__name_en", "payment_method", "note")
    list_filter = ("payment_method", "payment_date", "business")
