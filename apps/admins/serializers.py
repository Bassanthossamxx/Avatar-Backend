from rest_framework import serializers
from .models import BusinessAdmin, AdminSession


# ADMIN CREATE (superuser only)
class AdminCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = BusinessAdmin
        fields = ["id", "business", "full_name", "email", "password"]

    def validate(self, data):
        business = data["business"]
        current_count = BusinessAdmin.objects.filter(business=business).count()
        if current_count >= business.max_admins:
            raise serializers.ValidationError(
                {"detail": "This business has reached its maximum admin limit."}
            )
        return data

    def create(self, validated_data):
        password = validated_data.pop("password")
        admin = BusinessAdmin(**validated_data)
        admin.set_password(password)
        admin.save()
        return admin


class AdminSerializer(serializers.ModelSerializer):
    business_name = serializers.CharField(source="business.name_en", read_only=True)

    class Meta:
        model = BusinessAdmin
        fields = [
            "id",
            "full_name",
            "email",
            "business",
            "business_name",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class AdminSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminSession
        fields = [
            "id",
            "admin",
            "device_id",
            "ip_address",
            "user_agent",
            "is_active",
            "created_at",
            "last_used",
        ]
        read_only_fields = fields
