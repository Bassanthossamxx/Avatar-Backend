from django.urls import path
from .views import (
    DashboardAvatarListView,
    DashboardVoiceListView,
    DashboardAvatarConfigView,
)


# Dashboard endpoints (Business selection - avatar + voice only)
urlpatterns = [
    path('avatars/', DashboardAvatarListView.as_view(), name='dashboard-avatar-list'),
    path('voices/', DashboardVoiceListView.as_view(), name='dashboard-voice-list'),
    path('avatar/config/', DashboardAvatarConfigView.as_view(), name='dashboard-avatar-config'),
]
