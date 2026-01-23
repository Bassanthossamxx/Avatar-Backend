from datetime import datetime, timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken

from config.permissions import IsSuperUser
from .serializers import (
    SuperuserTokenSerializer,
    SuperuserLogoutSerializer,
    SuperuserProfileSerializer,
    SuperuserChangePasswordSerializer,
)


class SuperuserLoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        """Exchange valid superuser credentials for access/refresh JWT pair."""
        serializer = SuperuserTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        refresh['is_superuser'] = True
        refresh_expires_at = datetime.fromtimestamp(refresh['exp'], tz=timezone.utc).isoformat().replace('+00:00', 'Z')

        return Response(
            {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'refresh_expires_at': refresh_expires_at,
            },
            status=status.HTTP_200_OK,
        )


class SuperuserLogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """Blacklist the submitted refresh token to invalidate the session."""
        serializer = SuperuserLogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data['token']
        token.blacklist()

        return Response({'detail': 'Logged out successfully.'}, status=status.HTTP_205_RESET_CONTENT)


class SuperuserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]

    def get(self, request, *args, **kwargs):
        """Return profile info for the authenticated superuser."""
        serializer = SuperuserProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SuperuserChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsSuperUser]

    def post(self, request, *args, **kwargs):
        """Change password for the authenticated superuser."""
        serializer = SuperuserChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])

        return Response({"detail": "Password changed successfully."}, status=status.HTTP_200_OK)



