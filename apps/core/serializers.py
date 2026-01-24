from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

from .models import SuperuserProfile


class SuperuserTokenSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        """Validate credentials and ensure the user is an active superuser."""
        username = attrs.get('username')
        password = attrs.get('password')

        if not username or not password:
            raise serializers.ValidationError('Username and password are required.')

        user = authenticate(username=username, password=password)
        if user is None or not user.is_active or not user.is_superuser:
            raise serializers.ValidationError('Invalid credentials or insufficient permissions.')

        attrs['user'] = user
        return attrs


class SuperuserLogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        """Ensure we can parse and blacklist the provided refresh token."""
        token_str = attrs.get('refresh')
        try:
            attrs['token'] = RefreshToken(token_str)
        except TokenError as exc:  # pragma: no cover - simplejwt handles details
            raise serializers.ValidationError({'refresh': str(exc)}) from exc
        return attrs


class SuperuserProfileSerializer(serializers.ModelSerializer):
    profile_image = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "profile_image",
            "is_superuser",
            "is_staff",
            "is_active",
            "last_login",
            "date_joined",
        ]
        read_only_fields = fields

    def get_profile_image(self, obj):
        profile = getattr(obj, "superuser_profile", None)
        if not profile or not profile.profile_image:
            return None
        request = self.context.get("request")
        url = profile.profile_image.url
        return request.build_absolute_uri(url) if request else url


class SuperuserProfileUpdateSerializer(serializers.ModelSerializer):
    profile_image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = get_user_model()
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "profile_image",
        ]

    def update(self, instance, validated_data):
        profile_image = validated_data.pop("profile_image", None)
        instance = super().update(instance, validated_data)

        if profile_image is not None:
            profile, _ = SuperuserProfile.objects.get_or_create(user=instance)
            profile.profile_image = profile_image
            profile.save(update_fields=["profile_image", "updated_at"])

        return instance


class SuperuserChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)

        if not user or not user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")

        old_password = attrs.get("old_password")
        new_password = attrs.get("new_password")
        confirm_new_password = attrs.get("confirm_new_password")

        if not user.check_password(old_password):
            raise serializers.ValidationError({"old_password": "Old password is incorrect."})

        if new_password != confirm_new_password:
            raise serializers.ValidationError({"confirm_new_password": "Passwords do not match."})

        validate_password(new_password, user=user)

        return attrs
