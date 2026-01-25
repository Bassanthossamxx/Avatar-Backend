from django.urls import path
from .views import (
    DashboardAvatarListView,
    DashboardAvatarConfigView,
)


# Dashboard endpoints (Business selection - avatar only)
urlpatterns = [
    path('avatars/', DashboardAvatarListView.as_view(), name='dashboard-avatar-list'),
    path('avatar/config/', DashboardAvatarConfigView.as_view(), name='dashboard-avatar-config'),
]
