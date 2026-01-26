from rest_framework import serializers
from .models import Business, BusinessPayment, Client
from apps.admins.serializers import AdminSerializer
import base64
import mimetypes

from PIL import Image


def _build_absolute_media_url(request, url: str | None) -> str | None:
    if not url:
        return None
    if request is None:
        return url
    return request.build_absolute_uri(url)


def _build_business_logo_data_url(obj: Business) -> str | None:
    if not obj.logo_content:
        return None

    content_type = (obj.logo_content_type or "").strip()
    if not content_type:
        content_type, _ = mimetypes.guess_type(obj.logo_file_name or "")
    if not content_type:
        content_type = "application/octet-stream"

    encoded = base64.b64encode(obj.logo_content).decode("ascii")
    return f"data:{content_type};base64,{encoded}"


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
    logo = serializers.SerializerMethodField()

    def get_logo(self, obj):
        return _build_business_logo_data_url(obj)

    class Meta:
        model = Business
        fields = [
            'id',
            'name_en',
            'name_ar',
            'logo',
            'category',
            'country',
            'city',
            'domain_url',
            'max_admins',
        ]


class BusinessMiniSerializer(serializers.ModelSerializer):
    logo = serializers.SerializerMethodField()

    def get_logo(self, obj):
        return _build_business_logo_data_url(obj)

    class Meta:
        model = Business
        fields = [
            'id',
            'name_en',
            'name_ar',
            'logo',
            'category',
            'country',
            'city',
            'domain_url',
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
    logo = serializers.SerializerMethodField()
    payments = serializers.SerializerMethodField()
    clients = ClientSerializer(many=True, read_only=True)
    admins = AdminSerializer(many=True, read_only=True)
    avatarconfig = serializers.SerializerMethodField()
    heygen_api_key = serializers.SerializerMethodField()

    def get_logo(self, obj):
        return _build_business_logo_data_url(obj)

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
            'logo',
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
    # Upload logo as multipart/form-data. Stored in DB (content + metadata).
    logo = serializers.FileField(write_only=True, required=False, allow_null=True)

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
            'logo',
        ]

    def validate_logo(self, file):
        if file is None:
            return None

        content_type = getattr(file, "content_type", "") or ""
        allowed = {"image/png", "image/jpeg", "image/webp", "image/gif"}
        if content_type not in allowed:
            raise serializers.ValidationError(
                f"Invalid logo type. Allowed: {', '.join(sorted(allowed))}."
            )

        max_bytes = 5 * 1024 * 1024
        size = getattr(file, "size", None)
        if size is not None and size > max_bytes:
            raise serializers.ValidationError("Logo too large (max 5MB).")

        # Verify bytes are a real image (best-effort).
        try:
            file.seek(0)
            Image.open(file).verify()
        except Exception:
            raise serializers.ValidationError("Invalid image file.")
        finally:
            try:
                file.seek(0)
            except Exception:
                pass

        return file

    def _apply_logo(self, instance: Business, file):
        if file is None:
            instance.logo_file_name = ""
            instance.logo_content = None
            instance.logo_content_type = ""
            instance.logo_size_bytes = None
            return

        file_bytes = file.read()
        instance.logo_file_name = getattr(file, "name", "") or ""
        instance.logo_content_type = getattr(file, "content_type", "") or ""
        instance.logo_content = file_bytes
        instance.logo_size_bytes = len(file_bytes)

    def create(self, validated_data):
        logo_file = validated_data.pop("logo", None)
        instance = Business.objects.create(**validated_data)
        if logo_file is not None:
            self._apply_logo(instance, logo_file)
            instance.save(update_fields=[
                "logo_file_name",
                "logo_content",
                "logo_content_type",
                "logo_size_bytes",
            ])
        return instance

    def update(self, instance, validated_data):
        logo_file = validated_data.pop("logo", serializers.empty)
        instance = super().update(instance, validated_data)

        # If logo provided (even null), apply it.
        if logo_file is not serializers.empty:
            self._apply_logo(instance, logo_file)
            instance.save(update_fields=[
                "logo_file_name",
                "logo_content",
                "logo_content_type",
                "logo_size_bytes",
            ])

        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Return logo as data URL string (not the uploaded file object)
        data["logo"] = _build_business_logo_data_url(instance)
        return data
