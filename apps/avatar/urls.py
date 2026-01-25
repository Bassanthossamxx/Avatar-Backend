from django.urls import path
from .views import (
    # AI Engineer endpoints
    AvatarListCreateView,
    AvatarDetailView,
    ContextCreateView,
    ContextUpdateView,
    # Dashboard endpoints
    DashboardAvatarListView,
    DashboardAvatarConfigView,
)

# AI Engineer endpoints (Superuser only) - included under /api/ai/
ai_urlpatterns = [
    # Avatars
    path('avatars/', AvatarListCreateView.as_view(), name='ai-avatar-list'),
    path('avatars/<int:id>/', AvatarDetailView.as_view(), name='ai-avatar-detail'),

    # Contexts
    path('contexts/', ContextCreateView.as_view(), name='ai-context-create'),
    path('contexts/<int:id>/', ContextUpdateView.as_view(), name='ai-context-update'),
]

# Dashboard endpoints (Business selection - avatar only) - included under /api/dashboard/
dashboard_urlpatterns = [
    path('avatars/', DashboardAvatarListView.as_view(), name='dashboard-avatar-list'),
    path('avatar/config/', DashboardAvatarConfigView.as_view(), name='dashboard-avatar-config'),
]

# Default urlpatterns for simple include
urlpatterns = ai_urlpatterns
