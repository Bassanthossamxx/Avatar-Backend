from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView
)
from rest_framework.permissions import IsAuthenticated

from config.permissions import IsSuperUser
from .models import Business, BusinessPayment
from .serializers import (
    BusinessListSerializer,
    BusinessCreateSerializer,
    BusinessDetailSerializer,
    BusinessPaymentSerializer
)

class BusinessListCreateView(ListCreateAPIView):
    queryset = Business.objects.all().order_by('name_en')
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BusinessListSerializer
        return BusinessCreateSerializer


class BusinessDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Business.objects.all()
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BusinessDetailSerializer
        return BusinessCreateSerializer


class PaymentListCreateView(ListCreateAPIView):
    serializer_class = BusinessPaymentSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_queryset(self):
        qs = BusinessPayment.objects.all()
        business_id = self.request.query_params.get('business')
        if business_id:
            qs = qs.filter(business_id=business_id)
        return qs.order_by('-payment_date')

    def perform_create(self, serializer):
        business_id = self.request.data.get('business_id')
        business = Business.objects.get(id=business_id)
        serializer.save(business=business)


class PaymentDetailView(RetrieveUpdateDestroyAPIView):
    queryset = BusinessPayment.objects.all()
    serializer_class = BusinessPaymentSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]
