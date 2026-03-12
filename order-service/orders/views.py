from decimal import Decimal
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Order, OrderItem
from .serializers import OrderSerializer, CreateOrderSerializer, OrderStatusSerializer
from .services import fetch_cart, clear_cart, reduce_book_stock, publish_order_event


class OrderCreateView(APIView):
    """
    POST /api/orders/ — Tạo đơn hàng từ giỏ hàng hiện tại của khách.

    Luồng:
      1. Lấy giỏ hàng từ Cart Service.
      2. Tạo Order + OrderItems trong DB.
      3. Giảm tồn kho mỗi sách (Book Service).
      4. Xoá giỏ hàng (Cart Service).
      5. Publish event `order.created` lên RabbitMQ (kích hoạt Payment & Ship).
    """

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer_id = data['customer_id']

        cart = fetch_cart(customer_id)
        if not cart or not cart.get('items'):
            return Response({'error': 'Giỏ hàng trống hoặc không tìm thấy.'}, status=status.HTTP_400_BAD_REQUEST)

        order = Order.objects.create(
            customer_id=customer_id,
            shipping_address=data['shipping_address'],
            note=data.get('note', ''),
        )

        total = Decimal('0')
        for item in cart['items']:
            unit_price = Decimal(str(item['unit_price']))
            quantity = item['quantity']
            OrderItem.objects.create(
                order=order,
                book_id=item['book_id'],
                book_title=item.get('book_title', ''),
                unit_price=unit_price,
                quantity=quantity,
            )
            total += unit_price * quantity
            reduce_book_stock(item['book_id'], quantity)

        order.total_amount = total
        order.status = Order.Status.CONFIRMED
        order.save()

        clear_cart(customer_id)

        publish_order_event('created', {
            'order_id': order.pk,
            'customer_id': customer_id,
            'total_amount': str(total),
            'shipping_address': order.shipping_address,
            'items': cart['items'],
        })

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    """GET /api/orders/<id>/ — Xem chi tiết và trạng thái đơn hàng."""

    def get(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        return Response(OrderSerializer(order).data)


class OrderStatusUpdateView(APIView):
    """PATCH /api/orders/<id>/status/ — Cập nhật trạng thái đơn hàng (nội bộ)."""

    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerOrderListView(APIView):
    """GET /api/orders/customer/<customer_id>/ — Danh sách đơn hàng của khách."""

    def get(self, request, customer_id):
        orders = Order.objects.filter(customer_id=customer_id)
        return Response(OrderSerializer(orders, many=True).data)
