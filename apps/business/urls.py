from django.urls import path
from .views import (
    BusinessListCreateView,
    BusinessDetailView,
    PaymentListCreateView,
    PaymentDetailView,
)

urlpatterns = [
    path('business/', BusinessListCreateView.as_view(), name='business-list'),
    path('business/<uuid:id>/', BusinessDetailView.as_view(), name='business-detail'),

    path('payments/', PaymentListCreateView.as_view(), name='payment-list'),
    path('payments/<int:id>/', PaymentDetailView.as_view(), name='payment-detail'),
]
