from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from config.permissions import IsSuperUser
from .models import Voice, Avatar, Context, BusinessAvatarConfig, HeyGenConfig
from .serializers import (
    VoiceSerializer,
    VoiceCreateSerializer,
    AvatarSerializer,
    AvatarCreateSerializer,
    ContextSerializer,
    ContextCreateSerializer,
    BusinessAvatarConfigSerializer,
    BusinessAvatarConfigCreateSerializer,
    BusinessAvatarConfigAICreateSerializer,
    HeyGenConfigSerializer,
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
    queryset = Avatar.objects.select_related('default_voice').all()
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AvatarCreateSerializer
        return AvatarSerializer


class AvatarDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET/PUT/PATCH/DELETE: Manage a single avatar (AI Engineer only)
    """
    queryset = Avatar.objects.select_related('default_voice').all()
    serializer_class = AvatarSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]


# --- CONTEXT ENDPOINTS ---

class ContextListCreateView(ListCreateAPIView):
    """
    GET: List contexts (filter by business_id)
    POST: Create a new context for a business (AI Engineer only)
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_queryset(self):
        queryset = Context.objects.select_related('business').all()
        business_id = self.request.query_params.get('business_id')
        if business_id:
            queryset = queryset.filter(business_id=business_id)
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ContextCreateSerializer
        return ContextSerializer


class ContextDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET/PUT/PATCH/DELETE: Manage a single context (AI Engineer only)
    """
    queryset = Context.objects.select_related('business').all()
    serializer_class = ContextSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]


# --- AVATAR CONFIG (AI Engineer - Full Control) ---

class AvatarConfigAIView(APIView):
    """
    AI Engineer endpoint to create/update full config including context.
    GET: Get config by business_id
    POST: Create or update config (includes context_id)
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
                'avatar', 'avatar__default_voice', 'voice', 'business'
            ).get(business_id=business_id)
            return Response(BusinessAvatarConfigSerializer(config).data)
        except BusinessAvatarConfig.DoesNotExist:
            return Response(
                {'detail': 'No config found for this business'},
                status=status.HTTP_404_NOT_FOUND
            )

    def post(self, request):
        """Create or update a business avatar config (AI Engineer)."""
        business_id = request.data.get('business_id')

        # Check if config exists for update
        existing_config = None
        if business_id:
            existing_config = BusinessAvatarConfig.objects.filter(
                business_id=business_id
            ).first()

        if existing_config:
            serializer = BusinessAvatarConfigAICreateSerializer(
                existing_config,
                data=request.data,
                partial=True
            )
        else:
            serializer = BusinessAvatarConfigAICreateSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        config = serializer.save()

        return Response(
            {
                'detail': 'Config updated successfully' if existing_config else 'Config created successfully',
                'config': BusinessAvatarConfigSerializer(config).data
            },
            status=status.HTTP_200_OK if existing_config else status.HTTP_201_CREATED
        )


# --- HEYGEN GLOBAL CONFIG (AI Engineer Only) ---

class HeyGenConfigView(APIView):
    """
    AI Engineer endpoint to manage the global HeyGen API Key.
    GET: Get current API Key configuration.
    POST: Update the API Key (only one record allowed).
    DELETE: Not allowed.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        config = HeyGenConfig.objects.first()
        if not config:
            return Response(
                {'detail': 'HeyGen configuration not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(HeyGenConfigSerializer(config).data)

    def post(self, request):
        config = HeyGenConfig.objects.first()
        if config:
            serializer = HeyGenConfigSerializer(config, data=request.data, partial=True)
        else:
            serializer = HeyGenConfigSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        config = serializer.save()

        return Response(
            {
                'detail': 'HeyGen API Key updated successfully.' if config.id else 'HeyGen API Key created successfully.',
                'config': HeyGenConfigSerializer(config).data
            },
            status=status.HTTP_200_OK if config.id else status.HTTP_201_CREATED
        )


# DASHBOARD ENDPOINTS (Business Selection)

class DashboardAvatarListView(APIView):
    """
    GET: List all avatars with their default voices.
    For dashboard to display available options.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        avatars = Avatar.objects.select_related('default_voice').all()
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
                'avatar', 'avatar__default_voice', 'voice', 'business'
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
        business_id = request.data.get('business_id')
        if not business_id:
            return Response(
                {'detail': 'business_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Config must exist (created by AI Engineer with context)
        try:
            existing_config = BusinessAvatarConfig.objects.get(business_id=business_id)
        except BusinessAvatarConfig.DoesNotExist:
            return Response(
                {'detail': 'No config found for this business. Initial setup required (Avatar + Voice select).'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BusinessAvatarConfigCreateSerializer(
            existing_config,
            data=request.data,
            partial=True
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
