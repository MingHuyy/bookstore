from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import RetrieveUpdateAPIView

from .models import Customer
from .serializers import CustomerSerializer, CustomerRegisterSerializer


class CustomerRegisterView(APIView):
    """POST /api/customers/register/ — Đăng ký khách hàng mới."""

    def post(self, request):
        serializer = CustomerRegisterSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            return Response(
                CustomerSerializer(customer).data,
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerDetailView(RetrieveUpdateAPIView):
    """
    GET  /api/customers/<id>/ — Xem thông tin khách hàng.
    PUT  /api/customers/<id>/ — Cập nhật toàn bộ thông tin.
    PATCH /api/customers/<id>/ — Cập nhật một phần thông tin.
    """

    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = kwargs.pop('partial', False)
        return super().update(request, *args, **kwargs)


class CustomerListView(APIView):
    """GET /api/customers/ — Danh sách khách hàng (nội bộ)."""

    def get(self, request):
        customers = Customer.objects.filter(is_active=True)
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)
