from django.urls import path
from .views import (
    # AI Engineer endpoints
    VoiceListCreateView,
    VoiceDetailView,
    AvatarListCreateView,
    AvatarDetailView,
    ContextListCreateView,
    ContextDetailView,
    AvatarConfigAIView,
    HeyGenConfigView,
    # Dashboard endpoints
    DashboardAvatarListView,
    DashboardVoiceListView,
    DashboardAvatarConfigView,
)


# AI Engineer endpoints (Superuser only) - included under /api/ai/
ai_urlpatterns = [
    # Voices
    path('voices/', VoiceListCreateView.as_view(), name='ai-voice-list'),
    path('voices/<int:id>/', VoiceDetailView.as_view(), name='ai-voice-detail'),

    # Avatars
    path('avatars/', AvatarListCreateView.as_view(), name='ai-avatar-list'),
    path('avatars/<int:id>/', AvatarDetailView.as_view(), name='ai-avatar-detail'),

    # Contexts
    path('contexts/', ContextListCreateView.as_view(), name='ai-context-list'),
    path('contexts/<int:id>/', ContextDetailView.as_view(), name='ai-context-detail'),

    # Full config (AI Engineer)
    path('config/', AvatarConfigAIView.as_view(), name='ai-config'),

    # HeyGen Global Config
    path('heygen/config/', HeyGenConfigView.as_view(), name='ai-heygen-config'),
]

# Dashboard endpoints (Business selection - avatar + voice only) - included under /api/dashboard/
dashboard_urlpatterns = [
    path('avatars/', DashboardAvatarListView.as_view(), name='dashboard-avatar-list'),
    path('voices/', DashboardVoiceListView.as_view(), name='dashboard-voice-list'),
    path('avatar/config/', DashboardAvatarConfigView.as_view(), name='dashboard-avatar-config'),
]

# Default urlpatterns for simple include
urlpatterns = ai_urlpatterns
