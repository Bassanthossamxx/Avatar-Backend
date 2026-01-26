from django.urls import path
from .views import (
    BusinessListCreateView,
    BusinessDetailView,
    BusinessLogoView,
    PaymentListCreateView,
    PaymentDetailView,
    ClientListCreateView,
    ClientDetailView
)

urlpatterns = [
    # Business
    path('business/', BusinessListCreateView.as_view(), name='business-list'),
    path('business/<int:id>/', BusinessDetailView.as_view(), name='business-detail'),
    path('business/<int:id>/logo/', BusinessLogoView.as_view(), name='business-logo'),

    # Business Payments
    path('business/payments/', PaymentListCreateView.as_view(), name='payment-list'),
    path('business/payments/<int:id>/', PaymentDetailView.as_view(), name='payment-detail'),

    # Clients
    path('clients/', ClientListCreateView.as_view(), name='client-list'),
    path('clients/<int:id>/', ClientDetailView.as_view(), name='client-detail'),
]

