from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from .health import health_check

urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health-check'),

    # Base docs (Swagger) and schema
    path('', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-root'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # App routes
    path('api/', include(('apps.core.urls', 'core'), namespace='core')),
    path("ai/vectors/", include("apps.vectors.urls")),
    path('api/dashboard/', include(('apps.business.urls', 'business'), namespace='business')),
    path('api/dashboard/knowledge/', include(('apps.knowledge.urls', 'knowledge'), namespace='knowledge')),
    path("api/", include("apps.admins.urls")),

    # Avatar app routes
    path('api/ai/', include(('apps.avatar.urls', 'avatar_ai'), namespace='avatar_ai')),
    path('api/dashboard/', include('apps.avatar.urls_dashboard')),

]
if settings.DEBUG or True:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)