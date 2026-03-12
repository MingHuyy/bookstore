from rest_framework import serializers
from .models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'
        read_only_fields = ('id', 'tracking_number', 'created_at', 'updated_at')


class CreateShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ('order_id', 'customer_id', 'shipping_address', 'carrier', 'estimated_delivery', 'note')


class ShipmentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = ('id', 'status', 'note', 'delivered_at', 'updated_at')
        read_only_fields = ('id', 'updated_at')
