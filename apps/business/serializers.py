from rest_framework import serializers
from .models import Business, BusinessPayment

class BusinessListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            'id',
            'name_en',
            'name_ar',
            'email',
            'phone',
            'category',
        ]


class BusinessPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessPayment
        fields = [
            'id',
            'amount_paid',
            'payment_method',
            'payment_date',
            'note',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class BusinessDetailSerializer(serializers.ModelSerializer):
    payments = serializers.SerializerMethodField()

    class Meta:
        model = Business
        fields = [
            'id',
            'name_en',
            'name_ar',
            'legal_name_en',
            'legal_name_ar',
            'tax_number',
            'commercial_register_number',
            'email',
            'phone',
            'domain_url',
            'country',
            'city',
            'address',
            'category',
            'max_admins',
            'created_at',
            'updated_at',
            'payments',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'payments']  # FIXED

    def get_payments(self, obj):
        qs = obj.payments.order_by('-payment_date')[:5]
        return BusinessPaymentSerializer(qs, many=True).data



class BusinessCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            'name_en',
            'name_ar',
            'legal_name_en',
            'legal_name_ar',
            'tax_number',
            'commercial_register_number',
            'email',
            'phone',
            'domain_url',
            'country',
            'city',
            'address',
            'category',
            'max_admins',
        ]
