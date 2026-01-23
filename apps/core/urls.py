from django.urls import path

from .views import (
    SuperuserLoginView,
    SuperuserLogoutView,
    SuperuserProfileView,
    SuperuserChangePasswordView,
)

app_name = 'core'

urlpatterns = [
    path('superuser/login/', SuperuserLoginView.as_view(), name='superuser-login'),
    path('superuser/logout/', SuperuserLogoutView.as_view(), name='superuser-logout'),
    path('superuser/me/', SuperuserProfileView.as_view(), name='superuser-profile'),
    path('superuser/change/password/', SuperuserChangePasswordView.as_view(), name='superuser-change-password'),
]
