from rest_framework import serializers
from .models import Voice, Avatar, Context, BusinessAvatarConfig
from apps.business.models import Business

# VOICE SERIALIZERS

class VoiceSerializer(serializers.ModelSerializer):
    """Voice serializer for listing and creating voices."""

    class Meta:
        model = Voice
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'language',
            'gender',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class VoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a voice (AI Engineer only)."""

    class Meta:
        model = Voice
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'language',
            'gender',
        ]


# AVATAR SERIALIZERS

class AvatarSerializer(serializers.ModelSerializer):
    """Avatar serializer."""

    class Meta:
        model = Avatar
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'preview_url',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class AvatarCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating an avatar (AI Engineer only)."""
    class Meta:
        model = Avatar
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'preview_url',
        ]


# CONTEXT SERIALIZERS (AI Engineer only)

class ContextSerializer(serializers.ModelSerializer):
    """Context serializer for AI Engineer."""
    business_name = serializers.CharField(source='business.name_en', read_only=True)

    class Meta:
        model = Context
        fields = [
            'id',
            'uuid_heygen',
            'title',
            'business',
            'business_name',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'business_name']


class ContextCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a context (AI Engineer only)."""
    business_id = serializers.PrimaryKeyRelatedField(
        queryset=Business.objects.all(),
        source='business',
        write_only=True
    )

    class Meta:
        model = Context
        fields = [
            'id',
            'uuid_heygen',
            'title',
            'business_id',
        ]


class ContextUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a context (AI Engineer only). Business is immutable."""

    class Meta:
        model = Context
        fields = [
            'uuid_heygen',
            'title',
        ]


# BUSINESS AVATAR CONFIG SERIALIZERS

class BusinessAvatarConfigSerializer(serializers.ModelSerializer):
    """Full config serializer for reading."""
    avatar = AvatarSerializer(read_only=True)
    voice = VoiceSerializer(read_only=True)
    context = serializers.SerializerMethodField()
    business_name = serializers.CharField(source='business.name_en', read_only=True)

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'id',
            'business',
            'business_name',
            'avatar',
            'voice',
            'context',
            'updated_at',
        ]
        read_only_fields = fields

    def get_context(self, obj):
        try:
            context = obj.business.context
            return ContextSerializer(context).data
        except Exception:
            return None


class BusinessAvatarConfigCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating business avatar config.
    Dashboard can only set avatar. Voice is automatically set to default.
    Context is set by AI Engineer via separate endpoint.
    """
    business_id = serializers.PrimaryKeyRelatedField(
        queryset=Business.objects.all(),
        source='business'
    )
    avatar_id = serializers.PrimaryKeyRelatedField(
        queryset=Avatar.objects.all(),
        source='avatar'
    )
    voice_id = serializers.PrimaryKeyRelatedField(
        queryset=Voice.objects.all(),
        source='voice',
        required=False,
        allow_null=True
    )

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'business_id',
            'avatar_id',
            'voice_id',
        ]

    def validate(self, attrs):
        # Dashboard may update avatar and optionally voice.
        # If voice is omitted, keep the existing voice (or None for new records).
        return attrs


# OUTPUT SERIALIZER (Final Response Shape)

class AvatarConfigOutputSerializer(serializers.ModelSerializer):
    """
    Final response shape for avatarconfig.
    Returns only HeyGen UUIDs - no internal IDs exposed.
    Required for login/business details:
    - always include avatar_id + context_id
    - include voice_id only if present
    """
    avatar_id = serializers.CharField(source='avatar.uuid_heygen')
    avatar_name = serializers.CharField(source='avatar.name')
    avatar_preview_url = serializers.CharField(source='avatar.preview_url')
    context_id = serializers.SerializerMethodField()
    voice_id = serializers.SerializerMethodField()

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'avatar_id',
            'avatar_name',
            'avatar_preview_url',
            'context_id',
            'voice_id',
        ]


    def get_context_id(self, obj):
        try:
            return obj.business.context.uuid_heygen
        except Exception:
            return None

    def get_voice_id(self, obj):
        try:
            if obj.voice_id:
                return obj.voice.uuid_heygen
            return None
        except Exception:
            return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Requirement: if there is voice_id return it, else do not return voice_id
        if data.get('voice_id') is None:
            data.pop('voice_id', None)
        return data


def get_avatarconfig_for_business(business):
    """
    Helper function to get avatarconfig for a business.
    Returns serialized data or None.
    """
    try:
        config = BusinessAvatarConfig.objects.select_related(
            'avatar', 'voice'
        ).get(business=business)
        return AvatarConfigOutputSerializer(config).data
    except BusinessAvatarConfig.DoesNotExist:
        # Fallback: if a HeyGen context exists for the business, return it even
        # when avatar/voice config is not created yet.
        try:
            context_uuid = business.context.uuid_heygen
        except Exception:
            context_uuid = None

        if context_uuid:
            return {"context_id": context_uuid}

        return None
