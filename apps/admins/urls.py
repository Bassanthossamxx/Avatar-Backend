from django.urls import path
from .views import (
    AdminCreateView,
    AdminLoginView,
    AdminLogoutView,
    AdminListView,
    AdminUpdateDeleteView,
)

urlpatterns = [
    # Superuser create admin
    path("dashboard/admin/create/", AdminCreateView.as_view(), name="admin-create"),
    path("dashboard/admin/manage/", AdminUpdateDeleteView.as_view(), name="admin-update-delete"),

    # Admin login/logout
    path("admin/login/", AdminLoginView.as_view(), name="admin-login"),
    path("admin/logout/", AdminLogoutView.as_view(), name="admin-logout"),

    # Superuser list admins
    path("dashboard/admins/", AdminListView.as_view(), name="admin-list"),
]
