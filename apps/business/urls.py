from django.urls import path
from .views import (
    BusinessListCreateView,
    BusinessDetailView,
    PaymentListCreateView,
    PaymentDetailView,
)

urlpatterns = [
    path('business/', BusinessListCreateView.as_view(), name='business-list'),
    path('business/<int:id>/', BusinessDetailView.as_view(), name='business-detail'),

    path('business/payments/', PaymentListCreateView.as_view(), name='payment-list'),
    path('business/payments/<int:id>/', PaymentDetailView.as_view(), name='payment-detail'),
]
