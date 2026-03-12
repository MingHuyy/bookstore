from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, AddToCartSerializer, UpdateCartItemSerializer
from .services import fetch_book_info


class CartView(APIView):
    """GET /api/carts/<customer_id>/ — Xem giỏ hàng của khách."""

    def get(self, request, customer_id):
        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)
        return Response(CartSerializer(cart).data)


class CartItemAddView(APIView):
    """POST /api/carts/<customer_id>/items/ — Thêm sản phẩm vào giỏ."""

    def post(self, request, customer_id):
        serializer = AddToCartSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        book_id = serializer.validated_data['book_id']
        quantity = serializer.validated_data['quantity']

        book_info = fetch_book_info(book_id)
        if not book_info:
            return Response(
                {'error': f"Sách #{book_id} không tồn tại hoặc dịch vụ sách không khả dụng."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if book_info.get('stock', 0) < quantity:
            return Response(
                {'error': "Số lượng tồn kho không đủ."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            book_id=book_id,
            defaults={
                'book_title': book_info.get('title', ''),
                'unit_price': book_info['price'],
                'quantity': quantity,
            },
        )

        if not created:
            item.quantity += quantity
            item.unit_price = book_info['price']
            item.save()

        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


class CartItemUpdateView(APIView):
    """
    PATCH  /api/carts/<customer_id>/items/<item_id>/ — Cập nhật số lượng.
    DELETE /api/carts/<customer_id>/items/<item_id>/ — Xoá sản phẩm khỏi giỏ.
    """

    def _get_item(self, customer_id, item_id):
        cart = get_object_or_404(Cart, customer_id=customer_id)
        return get_object_or_404(CartItem, pk=item_id, cart=cart)

    def patch(self, request, customer_id, item_id):
        item = self._get_item(customer_id, item_id)
        serializer = UpdateCartItemSerializer(item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(CartSerializer(item.cart).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, customer_id, item_id):
        item = self._get_item(customer_id, item_id)
        cart = item.cart
        item.delete()
        return Response(CartSerializer(cart).data)


class CartClearView(APIView):
    """DELETE /api/carts/<customer_id>/clear/ — Xoá toàn bộ giỏ hàng."""

    def delete(self, request, customer_id):
        cart = get_object_or_404(Cart, customer_id=customer_id)
        cart.items.all().delete()
        return Response({'detail': 'Giỏ hàng đã được xoá.'})
