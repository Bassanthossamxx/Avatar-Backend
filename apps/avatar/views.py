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
from .models import Avatar, Context, BusinessAvatarConfig
from .serializers import (
    AvatarSerializer,
    AvatarCreateSerializer,
    ContextSerializer,
    ContextCreateSerializer,
    ContextUpdateSerializer,
    BusinessAvatarConfigSerializer,
    BusinessAvatarConfigCreateSerializer,
    AvatarConfigOutputSerializer,
)

# AI ENGINEER ENDPOINTS (Superuser Only)

# --- AVATAR ENDPOINTS ---

class AvatarListCreateView(ListCreateAPIView):
    """
    GET: List all avatars with their voices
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
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return AvatarCreateSerializer
        return AvatarSerializer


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
    GET: List all avatars with their voices.
    For dashboard to display available options.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get(self, request):
        avatars = Avatar.objects.all()
        return Response(AvatarSerializer(avatars, many=True).data)


class DashboardAvatarConfigView(APIView):
    """
    Dashboard endpoint to get/update avatar selection only.
    Context is NOT managed here - only by AI Engineer.

    GET: Get current config by business_id
    POST: Update avatar selection (context must already exist)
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
                'avatar', 'avatar__voice', 'business'
            ).get(business_id=business_id)
            return Response(BusinessAvatarConfigSerializer(config).data)
        except BusinessAvatarConfig.DoesNotExist:
            return Response(
                {'detail': 'No config found for this business'},
                status=status.HTTP_404_NOT_FOUND
            )

    def post(self, request):
        """
        Update avatar selection only.
        Context must already be set by AI Engineer.
        """
        # Only accept business_id + avatar_id.
        payload = {
            'business_id': request.data.get('business_id', None),
            'avatar_id': request.data.get('avatar_id', None),
        }

        # Validate required fields and PKs with DRF-style errors.
        validation_serializer = BusinessAvatarConfigCreateSerializer(data=payload)
        if not validation_serializer.is_valid():
            return Response(validation_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        business = validation_serializer.validated_data['business']

        existing_config = BusinessAvatarConfig.objects.filter(business=business).first()
        created = existing_config is None

        serializer = BusinessAvatarConfigCreateSerializer(
            instance=existing_config,
            data=payload,
            partial=False,
        )
        serializer.is_valid(raise_exception=True)
        config = serializer.save()

        output = AvatarConfigOutputSerializer(config).data

        return Response(
            {
                'detail': 'Config created successfully' if created else 'Config updated successfully',
                'config': output,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
