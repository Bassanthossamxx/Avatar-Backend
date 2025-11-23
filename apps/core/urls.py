from django.urls import path

from .views import SuperuserLoginView, SuperuserLogoutView

app_name = 'core'

urlpatterns = [
    path('superuser/login/', SuperuserLoginView.as_view(), name='superuser-login'),
    path('superuser/logout/', SuperuserLogoutView.as_view(), name='superuser-logout'),
]
