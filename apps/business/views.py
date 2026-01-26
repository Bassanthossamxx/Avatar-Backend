from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404

from config.permissions import IsSuperUser
from .models import Business, BusinessPayment, Client
from .serializers import (
    BusinessListSerializer,
    BusinessCreateSerializer,
    BusinessDetailSerializer,
    BusinessPaymentSerializer,
    ClientSerializer
)


# Business List + Create
class BusinessListCreateView(ListCreateAPIView):
    queryset = Business.objects.all().order_by('name_en')
    permission_classes = [IsAuthenticated, IsSuperUser]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BusinessListSerializer
        return BusinessCreateSerializer


# Business Detail + Update + Delete
class BusinessDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Business.objects.all()
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BusinessDetailSerializer
        return BusinessCreateSerializer


# Payments List + Create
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
        business = get_object_or_404(Business, id=business_id)
        serializer.save(business=business)


# Payment Detail + Update + Delete
class PaymentDetailView(RetrieveUpdateDestroyAPIView):
    queryset = BusinessPayment.objects.all()
    serializer_class = BusinessPaymentSerializer
    lookup_field = 'id'
    permission_classes = [IsAuthenticated, IsSuperUser]

class ClientListCreateView(ListCreateAPIView):
    serializer_class = ClientSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_queryset(self):
        queryset = Client.objects.all()
        business_id = self.request.query_params.get("business")
        if business_id:
            queryset = queryset.filter(business_id=business_id)
        return queryset.order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save()  # business_id handled in serializer


class ClientDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    lookup_field = "id"
    permission_classes = [IsAuthenticated, IsSuperUser]

    def perform_update(self, serializer):
        serializer.save()
