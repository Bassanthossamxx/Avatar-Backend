from rest_framework.views import APIView
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
    CreateAPIView,
    UpdateAPIView,
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from config.permissions import IsSuperUser
from .models import Voice, Avatar, Context, BusinessAvatarConfig
from .serializers import (
    VoiceSerializer,
    VoiceCreateSerializer,
    AvatarSerializer,
    AvatarCreateSerializer,
    ContextSerializer,
    ContextCreateSerializer,
    ContextUpdateSerializer,
    BusinessAvatarConfigSerializer,
    BusinessAvatarConfigCreateSerializer,
)

# AI ENGINEER ENDPOINTS (Superuser Only)

# --- VOICE ENDPOINTS ---

class VoiceListCreateView(ListCreateAPIView):
    """
    GET: List all voices
    POST: Create a new voice (AI Engineer only)
    """
    queryset = Voice.objects.all()
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return VoiceCreateSerializer
        return VoiceSerializer


class VoiceDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET/PUT/PATCH/DELETE: Manage a single voice (AI Engineer only)
    """
    queryset = Voice.objects.all()
    serializer_class = VoiceSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]


# --- AVATAR ENDPOINTS ---

class AvatarListCreateView(ListCreateAPIView):
    """
    GET: List all avatars with their default voices
    POST: Create a new avatar (AI Engineer only)
    """
    queryset = Avatar.objects.all()
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AvatarCreateSerializer
        return AvatarSerializer


class AvatarDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET/PUT/PATCH/DELETE: Manage a single avatar (AI Engineer only)
    """
    queryset = Avatar.objects.all()
    serializer_class = AvatarSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]


# --- CONTEXT ENDPOINTS ---

class ContextCreateView(CreateAPIView):
    """
    POST: Create a new context for a business (AI Engineer only)
    """
    permission_classes = [IsAuthenticated, IsSuperUser]
    serializer_class = ContextCreateSerializer

    def create(self, request, *args, **kwargs):
        """Create a context only if the business does not already have one."""
        business_id = request.data.get('business_id')
        if not business_id:
            return Response(
                {'detail': 'business_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        existing = Context.objects.filter(business_id=business_id).first()
        if existing:
            return Response(
                {
                    'detail': 'Context already exists for this business. Use PUT/PATCH on /ai/contexts/{id}/ to update.',
                    'context_id': existing.id,
                },
                status=status.HTTP_409_CONFLICT
            )

        serializer = ContextCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        context = serializer.save()

        return Response(
            {
                'detail': 'Context created successfully',
                'context': ContextSerializer(context).data,
            },
            status=status.HTTP_201_CREATED
        )


class ContextUpdateView(UpdateAPIView):
    """
    PUT/PATCH: Update a single context (AI Engineer only)
    """
    queryset = Context.objects.select_related('business').all()
    serializer_class = ContextUpdateSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]

    def update(self, request, *args, **kwargs):
        # Prevent changing the business of an existing context
        if 'business' in request.data or 'business_id' in request.data:
            return Response(
                {'detail': 'Context business cannot be changed.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        response = super().update(request, *args, **kwargs)

        # Return the full context shape (includes business + business_name) in responses.
        instance = self.get_object()
        response.data = ContextSerializer(instance).data
        return response


# DASHBOARD ENDPOINTS (Business Selection)

class DashboardAvatarListView(APIView):
    """
    GET: List all avatars with their default voices.
    For dashboard to display available options.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        avatars = Avatar.objects.all()
        return Response(AvatarSerializer(avatars, many=True).data)


class DashboardVoiceListView(APIView):
    """
    GET: List all available voices.
    For dashboard to display available options.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        voices = Voice.objects.all()
        return Response(VoiceSerializer(voices, many=True).data)


class DashboardAvatarConfigView(APIView):
    """
    Dashboard endpoint to get/update avatar + voice selection only.
    Context is NOT managed here - only by AI Engineer.

    GET: Get current config by business_id
    POST: Update avatar + voice selection (context must already exist)
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        business_id = request.query_params.get('business_id')
        if not business_id:
            return Response(
                {'detail': 'business_id query param required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            config = BusinessAvatarConfig.objects.select_related(
                'avatar', 'voice', 'business'
            ).get(business_id=business_id)
            return Response(BusinessAvatarConfigSerializer(config).data)
        except BusinessAvatarConfig.DoesNotExist:
            return Response(
                {'detail': 'No config found for this business'},
                status=status.HTTP_404_NOT_FOUND
            )

    def post(self, request):
        """
        Update avatar + voice selection only.
        Context must already be set by AI Engineer.
        """
        # Only accept business_id + avatar_id; voice is optional.
        # Also accept "voice" as an alias for "voice_id".
        incoming_voice = request.data.get('voice_id', None)
        if incoming_voice is None:
            incoming_voice = request.data.get('voice', None)

        payload = {
            'business_id': request.data.get('business_id', None),
            'avatar_id': request.data.get('avatar_id', None),
        }
        if 'voice_id' in request.data or 'voice' in request.data:
            payload['voice_id'] = incoming_voice

        # Validate required fields and PKs with DRF-style errors.
        validation_serializer = BusinessAvatarConfigCreateSerializer(data=payload)
        if not validation_serializer.is_valid():
            return Response(validation_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        business = validation_serializer.validated_data['business']

        # Config must exist (created by AI Engineer with context)
        try:
            existing_config = BusinessAvatarConfig.objects.get(business=business)
        except BusinessAvatarConfig.DoesNotExist:
            return Response(
                {'detail': 'No config found for this business. Initial setup required.'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BusinessAvatarConfigCreateSerializer(
            existing_config,
            data=payload,
            partial=False,
        )
        serializer.is_valid(raise_exception=True)
        config = serializer.save()

        return Response(
            {
                'detail': 'Config updated successfully',
                'config': BusinessAvatarConfigSerializer(config).data
            },
            status=status.HTTP_200_OK
        )
