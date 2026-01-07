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
    """Avatar serializer with default_voice details."""
    default_voice = VoiceSerializer(read_only=True)

    class Meta:
        model = Avatar
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'preview_url',
            'default_voice',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class AvatarCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating an avatar (AI Engineer only)."""
    default_voice_id = serializers.PrimaryKeyRelatedField(
        queryset=Voice.objects.all(),
        source='default_voice',
        write_only=True
    )

    class Meta:
        model = Avatar
        fields = [
            'id',
            'uuid_heygen',
            'name',
            'preview_url',
            'default_voice_id',
        ]

    def validate_default_voice_id(self, value):
        if not value:
            raise serializers.ValidationError("default_voice is required.")
        return value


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


# BUSINESS AVATAR CONFIG SERIALIZERS

class BusinessAvatarConfigSerializer(serializers.ModelSerializer):
    """Full config serializer for reading."""
    avatar = AvatarSerializer(read_only=True)
    voice = VoiceSerializer(read_only=True)
    context = ContextSerializer(read_only=True)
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


class BusinessAvatarConfigCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating business avatar config.
    Dashboard can only set avatar + voice.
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
        source='voice'
    )

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'business_id',
            'avatar_id',
            'voice_id',
        ]


class BusinessAvatarConfigAICreateSerializer(serializers.ModelSerializer):
    """
    Serializer for AI Engineer to create/update full config including context.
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
        source='voice'
    )
    context_id = serializers.PrimaryKeyRelatedField(
        queryset=Context.objects.all(),
        source='context'
    )

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'business_id',
            'avatar_id',
            'voice_id',
            'context_id',
        ]

    def validate(self, data):
        """Ensure context belongs to the specified business."""
        context = data.get('context')
        business = data.get('business')

        if context and business and context.business_id != business.id:
            raise serializers.ValidationError({
                'context_id': 'Context must belong to the specified business.'
            })
        return data


# OUTPUT SERIALIZER (Final Response Shape)

class AvatarConfigOutputSerializer(serializers.ModelSerializer):
    """
    Final response shape for avatarconfig.
    Returns only HeyGen UUIDs - no internal IDs exposed.

    Shape:
    {
        "avatar_uuid_heygen": "...",
        "avatar_name": "...",
        "avatar_preview_url": "...",
        "voice_uuid_heygen": "...",
        "context_uuid_heygen": "..."
    }
    """
    avatar_uuid_heygen = serializers.CharField(source='avatar.uuid_heygen')
    avatar_name = serializers.CharField(source='avatar.name')
    avatar_preview_url = serializers.CharField(source='avatar.preview_url')
    voice_uuid_heygen = serializers.CharField(source='voice.uuid_heygen')
    context_uuid_heygen = serializers.CharField(source='context.uuid_heygen')

    class Meta:
        model = BusinessAvatarConfig
        fields = [
            'avatar_uuid_heygen',
            'avatar_name',
            'avatar_preview_url',
            'voice_uuid_heygen',
            'context_uuid_heygen',
        ]


def get_avatarconfig_for_business(business):
    """
    Helper function to get avatarconfig for a business.
    Returns serialized data or None.
    """
    try:
        config = BusinessAvatarConfig.objects.select_related(
            'avatar', 'voice', 'context'
        ).get(business=business)
        return AvatarConfigOutputSerializer(config).data
    except BusinessAvatarConfig.DoesNotExist:
        return None
