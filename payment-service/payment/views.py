import uuid
from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Payment
from .serializers import PaymentSerializer, CreatePaymentSerializer, PaymentStatusSerializer


class PaymentCreateView(APIView):
    """POST /api/payments/ — Khởi tạo giao dịch thanh toán cho đơn hàng."""

    def post(self, request):
        serializer = CreatePaymentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if Payment.objects.filter(order_id=serializer.validated_data['order_id']).exists():
            return Response({'error': 'Đơn hàng này đã có giao dịch thanh toán.'}, status=status.HTTP_400_BAD_REQUEST)

        payment = serializer.save()

        # Simulate auto-confirm for COD
        if payment.method == Payment.Method.COD:
            payment.status = Payment.Status.SUCCESS
            payment.transaction_ref = f"COD-{uuid.uuid4().hex[:8].upper()}"
            payment.paid_at = timezone.now()
            payment.save()

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    """GET /api/payments/<id>/ — Trạng thái thanh toán."""

    def get(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk)
        return Response(PaymentSerializer(payment).data)


class PaymentByOrderView(APIView):
    """GET /api/payments/order/<order_id>/ — Lấy thanh toán theo đơn hàng."""

    def get(self, request, order_id):
        payment = get_object_or_404(Payment, order_id=order_id)
        return Response(PaymentSerializer(payment).data)


class PaymentConfirmView(APIView):
    """PATCH /api/payments/<id>/confirm/ — Xác nhận thanh toán thủ công."""

    def patch(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk)
        if payment.status != Payment.Status.PENDING:
            return Response({'error': 'Giao dịch không ở trạng thái chờ thanh toán.'}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = Payment.Status.SUCCESS
        payment.transaction_ref = request.data.get('transaction_ref', f"TXN-{uuid.uuid4().hex[:8].upper()}")
        payment.paid_at = timezone.now()
        payment.save()

        return Response(PaymentSerializer(payment).data)
