from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Shipment
from .serializers import ShipmentSerializer, CreateShipmentSerializer, ShipmentStatusSerializer


class ShipmentCreateView(APIView):
    """POST /api/shipments/ — Tạo đơn vận chuyển cho đơn hàng."""

    def post(self, request):
        serializer = CreateShipmentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if Shipment.objects.filter(order_id=serializer.validated_data['order_id']).exists():
            return Response({'error': 'Đơn hàng này đã có thông tin vận chuyển.'}, status=status.HTTP_400_BAD_REQUEST)

        shipment = serializer.save()
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentDetailView(APIView):
    """GET /api/shipments/<id>/ — Chi tiết vận chuyển."""

    def get(self, request, pk):
        shipment = get_object_or_404(Shipment, pk=pk)
        return Response(ShipmentSerializer(shipment).data)


class ShipmentByOrderView(APIView):
    """GET /api/shipments/order/<order_id>/ — Lấy vận chuyển theo đơn hàng."""

    def get(self, request, order_id):
        shipment = get_object_or_404(Shipment, order_id=order_id)
        return Response(ShipmentSerializer(shipment).data)


class ShipmentTrackView(APIView):
    """GET /api/shipments/track/<tracking_number>/ — Theo dõi bằng mã vận đơn."""

    def get(self, request, tracking_number):
        shipment = get_object_or_404(Shipment, tracking_number=tracking_number)
        return Response(ShipmentSerializer(shipment).data)


class ShipmentStatusUpdateView(APIView):
    """PATCH /api/shipments/<id>/status/ — Cập nhật trạng thái vận chuyển."""

    def patch(self, request, pk):
        shipment = get_object_or_404(Shipment, pk=pk)
        serializer = ShipmentStatusSerializer(shipment, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        new_status = request.data.get('status')
        if new_status == Shipment.Status.DELIVERED and not shipment.delivered_at:
            shipment.delivered_at = timezone.now()

        serializer.save()
        return Response(ShipmentSerializer(shipment).data)
