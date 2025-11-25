from django.urls import path
from .views import (
    AdminCreateView,
    AdminLoginView,
    AdminLogoutView,
    AdminProfileView,
    AdminListView,
    AdminDeviceView,
)

urlpatterns = [
    # Superuser create admin
    path("dashboard/admin/create/", AdminCreateView.as_view(), name="admin-create"),

    # Admin login/logout
    path("admin/login/", AdminLoginView.as_view(), name="admin-login"),
    path("admin/logout/", AdminLogoutView.as_view(), name="admin-logout"),

    # Admin profile & device
    path("admin/profile/", AdminProfileView.as_view(), name="admin-profile"),
    path("admin/device/", AdminDeviceView.as_view(), name="admin-device"),

    # Superuser list admins
    path("dashboard/admins/", AdminListView.as_view(), name="admin-list"),
]
