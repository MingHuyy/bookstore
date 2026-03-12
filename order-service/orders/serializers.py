from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'book_id', 'book_title', 'unit_price', 'quantity', 'subtotal')
        read_only_fields = ('id',)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 'customer_id', 'status', 'total_amount',
            'shipping_address', 'note', 'items', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'status', 'total_amount', 'created_at', 'updated_at')


class CreateOrderSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    shipping_address = serializers.CharField()
    note = serializers.CharField(required=False, allow_blank=True, default='')


class OrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('id', 'status', 'updated_at')
        read_only_fields = ('id', 'updated_at')
