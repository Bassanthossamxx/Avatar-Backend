from rest_framework.permissions import BasePermission
from apps.admins.models import BusinessAdmin

# SUPERUSER ACCESS ONLY
class IsSuperUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_superuser)

# CHECK IF ADMIN JWT IS VALID AND ADMIN EXISTS
# (AdminProfile is required)
class IsAdmin(BasePermission):
    message = "Admin authentication required."

    def has_permission(self, request, view):
        return hasattr(request, "admin") and isinstance(request.admin, BusinessAdmin)

# ADMIN MUST BELONG TO SAME BUSINESS
# Used for endpoints like:
# - update admin profile
# - manage resources
class IsAdminOfSameBusiness(BasePermission):
    message = "You do not belong to this business."

    def has_object_permission(self, request, view, obj):
        # obj must have a .business field
        if hasattr(obj, "business"):
            return hasattr(request, "admin") and obj.business_id == request.admin.business_id
        return False
