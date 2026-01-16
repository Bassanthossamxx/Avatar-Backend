from rest_framework import serializers
from .models import Business, BusinessPayment, Client
from apps.admins.serializers import AdminSerializer


# Client Serializer

class ClientSerializer(serializers.ModelSerializer):
    # For INPUT → accept business_id
    business_id = serializers.PrimaryKeyRelatedField(
        queryset=Business.objects.all(),
        source="business",
        write_only=True
    )

    # For OUTPUT → return business id only
    business = serializers.IntegerField(source="business.id", read_only=True)

    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "email",
            "phone",
            "business",
            "business_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "business"]

    def update(self, instance, validated_data):
        # Block switching business
        if "business" in validated_data:
            raise serializers.ValidationError(
                {"business_id": "Client cannot move to a different business."}
            )
        return super().update(instance, validated_data)

# Business List Serializer
class BusinessListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            'id',
            'name_en',
            'name_ar',
            'category',
            'country',
            'city',
            'domain_url',
            'max_admins',
        ]


# Business Payment Serializer
class BusinessPaymentSerializer(serializers.ModelSerializer):
    business_name_en = serializers.CharField(source="business.name_en", read_only=True)
    business_name_ar = serializers.CharField(source="business.name_ar", read_only=True)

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
            'business_name_en',
            'business_name_ar',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'business_name_en', 'business_name_ar']


# Business Detail Serializer
class BusinessDetailSerializer(serializers.ModelSerializer):
    payments = serializers.SerializerMethodField()
    clients = ClientSerializer(many=True, read_only=True)
    admins = AdminSerializer(many=True, read_only=True)
    avatarconfig = serializers.SerializerMethodField()
    heygen_api_key = serializers.SerializerMethodField()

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
            'domain_url',
            'country',
            'city',
            'address',
            'category',
            'max_admins',
            'created_at',
            'updated_at',
            'payments',
            'clients',
            'admins',
            'avatarconfig',
            'heygen_api_key',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
            'payments',
            'clients',
            'admins',
            'avatarconfig',
            'heygen_api_key',
        ]

    def get_payments(self, obj):
        qs = obj.payments.order_by('-payment_date')[:5]
        return BusinessPaymentSerializer(qs, many=True).data

    def get_avatarconfig(self, obj):
        """Return avatarconfig with HeyGen UUIDs only."""
        from apps.avatar.serializers import get_avatarconfig_for_business
        return get_avatarconfig_for_business(obj)

    def get_heygen_api_key(self, obj):
        from apps.avatar.models import HeyGenConfig
        heygen_config = HeyGenConfig.objects.first()
        return heygen_config.api_key if heygen_config else None



# Business Create / Update Serializer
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
            'domain_url',
            'country',
            'city',
            'address',
            'category',
            'max_admins',
        ]
