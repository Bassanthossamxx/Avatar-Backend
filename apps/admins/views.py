import uuid
import logging

import requests
from django.shortcuts import get_object_or_404
from django.conf import settings

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken, TokenError

from config.permissions import IsSuperUser
from .models import BusinessAdmin, AdminSession
from .serializers import (
    AdminCreateSerializer,
    AdminSerializer,
    AdminSessionSerializer
)


logger = logging.getLogger(__name__)


def ensure_heygen_context(email: str) -> tuple[bool, str | None]:
    """Generate/refresh HeyGen context for this email before completing login."""
    url = getattr(
        settings,
        "HEYGEN_CONTEXT_URL",
        "https://avatarai-kctyr.ondigitalocean.app/heygen/context",
    )

    try:
        # NOTE: the context service expects `admin_email` (see LiveAvatar context flow doc)
        resp = requests.post(url, json={"admin_email": email}, timeout=10)
    except requests.RequestException:
        return False, "Context service unavailable"

    if not (200 <= resp.status_code < 300):
        # Best-effort: return a useful message
        try:
            payload = resp.json()
            msg = payload.get("detail") or payload.get("message") or str(payload)
        except Exception:
            msg = resp.text.strip() or "Context service error"
        return False, msg

    # For 200 responses, prefer returning any message the service provides
    try:
        payload = resp.json()
        msg = payload.get("message")
    except Exception:
        msg = None

    return True, msg

# Helper: decode admin from access token
def get_admin_from_request(request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None

    try:
        token = auth.split(" ")[1]
        payload = AccessToken(token)

        admin_id = payload.get("admin_id", None)
        if not admin_id:
            return None

        admin = BusinessAdmin.objects.filter(id=admin_id, is_active=True).first()
        return admin
    except Exception:
        return None

# CREATE ADMIN (Superuser Only)
class AdminCreateView(APIView):
    permission_classes = [IsSuperUser]

    def post(self, request):
        serializer = AdminCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        admin = serializer.save()

        return Response(
            {
                "detail": "Admin created successfully",
                "admin": AdminSerializer(admin).data
            },
            status=201
        )

# UPDATE or DELETE ADMIN (Superuser Only)
class AdminUpdateDeleteView(APIView):
    permission_classes = [IsSuperUser]
    # UPDATE (PUT)
    def put(self, request):
        admin_id = request.data.get("id")
        if not admin_id or admin_id == 'undefined':
            return Response({"detail": "id is required"}, status=400)

        try:
            admin_id = int(admin_id)
        except (ValueError, TypeError):
            return Response({"detail": "Invalid id format"}, status=400)

        admin = get_object_or_404(BusinessAdmin, id=admin_id)

        serializer = AdminSerializer(admin, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"detail": "Admin updated successfully", "admin": serializer.data},
            status=200
        )
    # DELETE Admin
    def delete(self, request):
        admin_id = request.data.get("id")
        if not admin_id or admin_id == 'undefined':
            return Response({"detail": "id is required"}, status=400)

        try:
            admin_id = int(admin_id)
        except (ValueError, TypeError):
            return Response({"detail": "Invalid id format"}, status=400)

        admin = BusinessAdmin.objects.filter(id=admin_id).first()
        if not admin:
            return Response({"detail": "Admin not found"}, status=404)

        # deactivate sessions
        AdminSession.objects.filter(admin=admin).update(is_active=False)

        admin.delete()

        return Response({"detail": "Admin deleted successfully"}, status=200)


# ADMIN LOGIN — Single Device Only
class AdminLoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response({"detail": "email and password required"}, status=400)

        admin = BusinessAdmin.objects.filter(email=email, is_active=True).first()
        if not admin or not admin.check_password(password):
            return Response({"detail": "Invalid email or password"}, status=400)

        # Best-effort context provisioning (do NOT block login if upstream is down).
        ok, context_message = ensure_heygen_context(email)
        context_error = None
        if ok:
            if context_message:
                logger.info("HeyGen context provisioning ok for %s: %s", email, context_message)
            else:
                logger.info("HeyGen context provisioning ok for %s", email)
        else:
            context_error = context_message
            context_message = None
            logger.warning("HeyGen context provisioning failed for %s: %s", email, context_error)

        # Device fingerprint
        ip = request.META.get("REMOTE_ADDR", "")
        ua = request.META.get("HTTP_USER_AGENT", "")
        device_id = f"{ip}:{ua}"

        # Single device enforcement
        active = AdminSession.objects.filter(admin=admin, is_active=True).first()

        if active and active.device_id != device_id:
            return Response(
                {"detail": "Admin already logged in on another device."},
                status=409
            )

        if active:
            active.is_active = False
            active.save(update_fields=["is_active"])

        # New session
        session_token = uuid.uuid4().hex
        AdminSession.objects.create(
            admin=admin,
            token=session_token,
            device_id=device_id,
            ip_address=ip,
            user_agent=ua,
            is_active=True
        )

        # JWT
        refresh = RefreshToken()
        refresh["admin_id"] = admin.id

        access = refresh.access_token
        access["admin_id"] = admin.id  # FIXED — REQUIRED

        device_count = AdminSession.objects.filter(admin=admin, is_active=True).count()

        # Get avatar config for business
        from apps.avatar.serializers import get_avatarconfig_for_business
        avatarconfig = get_avatarconfig_for_business(admin.business)

        # Get global HeyGen API key
        from apps.avatar.models import HeyGenConfig
        heygen_config = HeyGenConfig.objects.first()
        heygen_api_key = heygen_config.api_key if heygen_config else None

        payload = {
            "access": str(access),
            "refresh": str(refresh),
            "device_count": device_count,
            "admin": {
                "id": admin.id,
                "full_name": admin.full_name,
                "email": admin.email,
                "business": admin.business_id,
            },
            "business": None,
            "business_logo": None,
            "avatarconfig": avatarconfig,
            "heygen_api_key": heygen_api_key,
        }

        # Business details for frontend convenience (includes logo)
        try:
            from apps.business.serializers import BusinessMiniSerializer
            payload["business"] = BusinessMiniSerializer(
                admin.business,
                context={"request": request},
            ).data
            payload["business_logo"] = payload["business"].get("logo") if payload["business"] else None
        except Exception:
            payload["business"] = None
            payload["business_logo"] = None
        # Keep context provisioning details out of the API response.
        # They are logged server-side to avoid returning noisy/null fields.
        return Response(payload, status=200)
# ADMIN LOGOUT
class AdminLogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "refresh token required"}, status=400)

        try:
            rt = RefreshToken(refresh_token)
            admin_id = rt.get("admin_id")
            rt.blacklist()
        except Exception:
            return Response({"detail": "Invalid refresh token"}, status=400)

        AdminSession.objects.filter(admin_id=admin_id).update(is_active=False)

        return Response({"detail": "Logged out successfully"}, status=205)

# LIST ADMINS FOR A BUSINESS (Superuser only)
class AdminListView(APIView):
    permission_classes = [IsSuperUser]

    def get(self, request):
        business_id = request.query_params.get("business")

        admins = BusinessAdmin.objects.all()
        if business_id:
            admins = admins.filter(business_id=business_id)

        data = list(
            admins.order_by("email").values("id", "email", "business_id")
        )
        return Response(data, status=200)
