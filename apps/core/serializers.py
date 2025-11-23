from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken, TokenError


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
